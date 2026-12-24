"""cvss31.py: the CVSS v3.1 base score of a vector, after FIRST's
specification (section 7). Use it as a module, or:

  python3 cvss31.py AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H
"""
import math
import sys

W = {"AV": {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.2},
     "AC": {"L": 0.77, "H": 0.44},
     "UI": {"N": 0.85, "R": 0.62},
     "C": {"H": 0.56, "L": 0.22, "N": 0.0},
     "I": {"H": 0.56, "L": 0.22, "N": 0.0},
     "A": {"H": 0.56, "L": 0.22, "N": 0.0}}
PR = {"U": {"N": 0.85, "L": 0.62, "H": 0.27},
      "C": {"N": 0.85, "L": 0.68, "H": 0.5}}
ORDER = ["AV", "AC", "PR", "UI", "S", "C", "I", "A"]


def roundup(x):
    """Round up to one decimal, the way the specification defines it."""
    i = round(x * 100000)
    if i % 10000 == 0:
        return i / 100000
    return (math.floor(i / 10000) + 1) / 10


def score(vector):
    """Return the base score, or raise ValueError for a bad vector."""
    text = vector.removeprefix("CVSS:3.1/")
    try:
        m = dict(part.split(":") for part in text.split("/"))
    except ValueError:
        raise ValueError("can't read the vector") from None
    if list(m) != ORDER or m["S"] not in PR or m["PR"] not in PR["U"] \
            or any(m[k] not in W[k] for k in W):
        raise ValueError("not a complete v3.1 base vector")
    iss = 1 - (1 - W["C"][m["C"]]) * (1 - W["I"][m["I"]]) * \
        (1 - W["A"][m["A"]])
    changed = m["S"] == "C"
    impact = 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02) ** 15 \
        if changed else 6.42 * iss
    expl = 8.22 * W["AV"][m["AV"]] * W["AC"][m["AC"]] * \
        PR[m["S"]][m["PR"]] * W["UI"][m["UI"]]
    if impact <= 0:
        return 0.0
    total = 1.08 * (impact + expl) if changed else impact + expl
    return roundup(min(total, 10))


def band(s):
    """The severity word that the specification gives a score."""
    return "None" if s == 0 else "Low" if s < 4 else "Medium" if s < 7 \
        else "High" if s < 9 else "Critical"


if __name__ == "__main__":
    for v in sys.argv[1:]:
        s = score(v)
        print(f"{s:4}  {band(s):8}  {v}")
