#!/usr/bin/env python3
"""make_pod.py: the proof-of-delivery scans for the delivered test
shipments, as small one-page PDFs, in pod/<ref>/. Names and dates are
made up. Run from corvane-lab/lab/portal-rc3. LAB ONLY."""
import os

DELIVERED = [  # ref, company, route, delivered, received by
    ("CVN-2612-06166", "Pentest Company A", "Gothenburg - Oslo",
     "2026-12-07 10:42", "K. Lund"),
    ("CVN-2612-06260", "Pentest Company B", "Budapest - Oslo",
     "2026-12-06 09:55", "M. Berg"),
    ("CVN-2612-06316", "Pentest Company B", "Manchester - Oslo",
     "2026-12-11 08:42", "M. Berg"),
]


def pdf(lines):
    text = "BT /F1 12 Tf 72 760 Td 16 TL " + " ".join(
        "(%s) '" % l.replace("(", "[").replace(")", "]")
        for l in lines) + " ET"
    objs = ["<< /Type /Catalog /Pages 2 0 R >>",
            "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842]"
            " /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            "<< /Length %d >>\nstream\n%s\nendstream" % (len(text), text),
            "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, offsets = b"%PDF-1.4\n", []
    for i, o in enumerate(objs, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (i, o.encode())
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" \
        % (len(objs) + 1, xref)
    return out


for ref, company, route, when, who in DELIVERED:
    os.makedirs(f"pod/{ref}", exist_ok=True)
    with open(f"pod/{ref}/pod-{ref}.pdf", "wb") as f:
        f.write(pdf(["Corvane Logistics - Proof of delivery", "",
                     f"Shipment {ref}", f"Consignee {company}",
                     f"Route {route}", f"Delivered {when} UTC",
                     f"Received by {who}", "Signature on file",
                     "", "LAB ONLY: made-up delivery note."]))
    print(f"pod/{ref}/pod-{ref}.pdf")
