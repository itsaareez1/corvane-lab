"""reg.py: read the register of findings and what is known about each.

findings.tsv   id, severity, chapter, title
chapters.tsv   chapter, day reported, area, owner
status.tsv     id, status, day, reference, note
themes.tsv     cause code, name, finding numbers
suppliers.tsv  supplier, what, finding numbers
"""
import datetime
import os

SEV = ["Critical", "High", "Medium", "Low"]
STATES = ["retested", "fixed", "partly", "accepted", "open"]
CLOSED = ("retested", "fixed")
HERE = os.path.dirname(os.path.abspath(__file__))


def rows(name):
    for line in open(os.path.join(HERE, name)):
        if line.strip() and not line.startswith("#"):
            yield line.rstrip("\n").split("\t")


def day(text):
    return datetime.date.fromisoformat(text) if text else None


def shown(text):
    """A title for the screen: secrets from never-print.txt are cut."""
    for line in open(os.path.join(HERE, "never-print.txt")):
        word = line.strip()
        if word and not word.startswith("#"):
            text = text.replace(word, "[CUT]")
    return text


def load(status="status.tsv"):
    chap = {int(c): (day(d), a, o) for c, d, a, o in rows("chapters.tsv")}
    cause, names = {}, {}
    for code, name, nums in rows("themes.tsv"):
        names[code] = name
        for n in nums.split():
            cause[int(n)] = code
    supplier = {}
    for who, _, nums in rows("suppliers.tsv"):
        for n in nums.split():
            supplier[int(n)] = who
    state = {}
    for r in rows(status):
        if r[0] != "id":
            r += [""] * (5 - len(r))
            state[r[0]] = r[1:5]
    out = []
    for fid, sev, ch, title in rows("findings.tsv"):
        if fid == "id":
            continue
        n = int(fid[1:])
        reported, area, owner = chap[int(ch)]
        s = state.get(fid, ["open", "", "", ""])
        out.append(dict(
            id=fid, n=n, severity=sev, chapter=int(ch), title=title,
            reported=reported, area=area, owner=owner, status=s[0],
            closed=day(s[1]), ref=s[2], note=s[3],
            cause=cause[n], supplier=supplier.get(n, "")))
    return out, names
