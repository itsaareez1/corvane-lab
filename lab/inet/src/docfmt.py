"""Tiny writers for the training documents: PDF and DOCX.

They write just enough structure for readers, exiftool and unzip to
see what real office documents carry: an Info dictionary in a PDF;
core and app properties, an attached template and comments in a
DOCX.
"""
import zipfile
from xml.sax.saxutils import escape


# ------------------------------------------------------------------ PDF
def _pdf_str(s):
    return "(" + s.replace("\\", "\\\\").replace("(", "\\(").replace(
        ")", "\\)") + ")"


def _wrap(text, width=88):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines or [""]


def write_pdf(path, info, pages):
    """pages: list of pages; each page is a list of (style, text),
    style in {"h1", "h2", "p", "small"}."""
    sizes = {"h1": 18, "h2": 13, "p": 10.5, "small": 8.5}
    objs = []

    def add(body):
        objs.append(body)
        return len(objs)

    font = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
               b"/Encoding /WinAnsiEncoding >>")
    bold = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold "
               b"/Encoding /WinAnsiEncoding >>")
    pages_id = len(objs) + 1
    objs.append(None)  # placeholder for /Pages
    kids = []
    for page in pages:
        y, ops = 790, []
        for style, text in page:
            size = sizes[style]
            fid = "F2" if style in ("h1", "h2") else "F1"
            width = {"h1": 52, "h2": 70, "p": 92, "small": 110}[style]
            y -= 6 if style in ("h1", "h2") else 2
            for line in _wrap(text, width):
                y -= size * 1.35
                ops.append(f"BT /{fid} {size} Tf 56 {y:.1f} Td "
                           f"{_pdf_str(line)} Tj ET")
            y -= 6
        stream = "\n".join(ops).encode("cp1252")
        content = add(b"<< /Length %d >>\nstream\n" % len(stream) + stream +
                      b"\nendstream")
        kids.append(add(
            b"<< /Type /Page /Parent %d 0 R /MediaBox [0 0 595 842] "
            b"/Resources << /Font << /F1 %d 0 R /F2 %d 0 R >> >> "
            b"/Contents %d 0 R >>" % (pages_id, font, bold, content)))
    objs[pages_id - 1] = (b"<< /Type /Pages /Kids [" +
                          b" ".join(b"%d 0 R" % k for k in kids) +
                          b"] /Count %d >>" % len(kids))
    catalog = add(b"<< /Type /Catalog /Pages %d 0 R >>" % pages_id)
    info_id = add(("<< " + " ".join(f"/{k} {_pdf_str(v)}"
                                    for k, v in info.items()) +
                   " >>").encode("cp1252"))
    out = bytearray(b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    for off in offsets:
        out += b"%010d 00000 n \n" % off
    out += (b"trailer\n<< /Size %d /Root %d 0 R /Info %d 0 R >>\n"
            b"startxref\n%d\n%%%%EOF\n" % (len(objs) + 1, catalog,
                                          info_id, xref))
    with open(path, "wb") as f:
        f.write(out)


# ----------------------------------------------------------------- DOCX
W = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/'
     'main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/'
     '2006/relationships"')


def _run(text, bold=False):
    rpr = "<w:rPr><w:b/></w:rPr>" if bold else ""
    return (f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}'
            f'</w:t></w:r>')


def write_docx(path, core, app, template_unc, paragraphs, comments):
    """paragraphs: list of (style, text, comment_id or None).
    comments: {id: (author, initials, date, text)}."""
    body = []
    for style, text, cid in paragraphs:
        ppr = (f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>'
               if style != "Normal" else "")
        if cid is None:
            body.append(f"<w:p>{ppr}{_run(text)}</w:p>")
        else:
            body.append(
                f'<w:p>{ppr}<w:commentRangeStart w:id="{cid}"/>'
                f'{_run(text)}<w:commentRangeEnd w:id="{cid}"/>'
                f'<w:r><w:commentReference w:id="{cid}"/></w:r></w:p>')
    document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                f'<w:document {W}><w:body>{"".join(body)}'
                f'<w:sectPr/></w:body></w:document>')
    comments_xml = (f'<?xml version="1.0" encoding="UTF-8" '
                    f'standalone="yes"?><w:comments {W}>' + "".join(
                        f'<w:comment w:id="{cid}" w:author="{escape(a)}" '
                        f'w:date="{d}" w:initials="{i}"><w:p>{_run(t)}'
                        f'</w:p></w:comment>'
                        for cid, (a, i, d, t) in comments.items()) +
                    "</w:comments>")
    settings = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                f'<w:settings {W}><w:attachedTemplate r:id="rId1"/>'
                f'</w:settings>')
    settings_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
        '2006/relationships"><Relationship Id="rId1" Type="http://schemas'
        '.openxmlformats.org/officeDocument/2006/relationships/'
        f'attachedTemplate" Target="{escape(template_unc)}" '
        'TargetMode="External"/></Relationships>')
    doc_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
        '2006/relationships"><Relationship Id="rId1" Type="http://schemas'
        '.openxmlformats.org/officeDocument/2006/relationships/settings" '
        'Target="settings.xml"/><Relationship Id="rId2" Type="http://'
        'schemas.openxmlformats.org/officeDocument/2006/relationships/'
        'comments" Target="comments.xml"/></Relationships>')
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
        '2006/relationships"><Relationship Id="rId1" Type="http://schemas'
        '.openxmlformats.org/officeDocument/2006/relationships/'
        'officeDocument" Target="word/document.xml"/><Relationship '
        'Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/'
        'relationships/metadata/core-properties" Target="docProps/'
        'core.xml"/><Relationship Id="rId3" Type="http://schemas.'
        'openxmlformats.org/officeDocument/2006/relationships/'
        'extended-properties" Target="docProps/app.xml"/>'
        '</Relationships>')
    ctypes = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
        'content-types"><Default Extension="rels" ContentType="application/'
        'vnd.openxmlformats-package.relationships+xml"/><Default '
        'Extension="xml" ContentType="application/xml"/><Override '
        'PartName="/word/document.xml" ContentType="application/vnd.'
        'openxmlformats-officedocument.wordprocessingml.document.main+xml"'
        '/><Override PartName="/word/settings.xml" ContentType="application/'
        'vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
        '<Override PartName="/word/comments.xml" ContentType="application/'
        'vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/'
        'vnd.openxmlformats-package.core-properties+xml"/><Override '
        'PartName="/docProps/app.xml" ContentType="application/vnd.'
        'openxmlformats-officedocument.extended-properties+xml"/></Types>')
    core_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/'
        'package/2006/metadata/core-properties" xmlns:dc="http://purl.org/'
        'dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f'<dc:title>{escape(core["title"])}</dc:title>'
        f'<dc:creator>{escape(core["creator"])}</dc:creator>'
        f'<cp:lastModifiedBy>{escape(core["lastModifiedBy"])}'
        '</cp:lastModifiedBy>'
        f'<cp:revision>{core["revision"]}</cp:revision>'
        '<dcterms:created xsi:type="dcterms:W3CDTF">'
        f'{core["created"]}</dcterms:created>'
        '<dcterms:modified xsi:type="dcterms:W3CDTF">'
        f'{core["modified"]}</dcterms:modified></cp:coreProperties>')
    app_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Properties xmlns="http://schemas.openxmlformats.org/'
        'officeDocument/2006/extended-properties">'
        f'<Template>{escape(app["Template"])}</Template>'
        f'<TotalTime>{app["TotalTime"]}</TotalTime>'
        f'<Pages>{app["Pages"]}</Pages>'
        f'<Application>{escape(app["Application"])}</Application>'
        f'<Company>{escape(app["Company"])}</Company>'
        f'<AppVersion>{app["AppVersion"]}</AppVersion></Properties>')
    stamp = (2026, 11, 23, 16, 4, 0)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in [("[Content_Types].xml", ctypes),
                           ("_rels/.rels", root_rels),
                           ("docProps/core.xml", core_xml),
                           ("docProps/app.xml", app_xml),
                           ("word/document.xml", document),
                           ("word/_rels/document.xml.rels", doc_rels),
                           ("word/settings.xml", settings),
                           ("word/_rels/settings.xml.rels", settings_rels),
                           ("word/comments.xml", comments_xml)]:
            info = zipfile.ZipInfo(name, stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
