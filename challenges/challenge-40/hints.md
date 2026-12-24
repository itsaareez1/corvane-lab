# Hints for Range Challenge 40

**Hint 1.** For each finding that has a vector, ask `cvss31.py` for
the score. Three things can go wrong: the script refuses the vector,
the score differs from the one in the report, or the score's word
(Low, Medium, High, Critical) differs from the rating.

**Hint 2.** A rating may differ from the score's word, if the finding
says why. A finding without a vector is in order if it says why it
has none. A vector may begin with `CVSS:3.1/`.

**Hint 3.** A loop saves typing. In `/root/ch40`:

    python3 - <<'END'
    import yaml, cvss31
    for f in yaml.safe_load(open("challenge-40/report.yaml")):
        if f.get("cvss"):
            try:
                s = cvss31.score(f["cvss"])
                print(f["id"], f["score"], s, cvss31.band(s),
                      f["severity"], bool(f.get("severity-reason")))
            except ValueError as e:
                print(f["id"], "vector:", e)
    END
