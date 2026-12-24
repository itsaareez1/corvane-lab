# Range Challenge 9: Review the Draft

**Chapter:** 9, Threat Modeling
**Difficulty:** Starter
**Needs:** Kali with `jq` (it's in the lab image). Threat Dragon from
Chapter 9 is useful but optional. No lab targets: this challenge is
analysis only.

## The brief

A colleague has drafted a threat model of Corvane's carrier file
drop, sftp01, and asked you to review it before Marta sends it to
Daniel. You have two files in `files/`:

- `carrier-filedrop.json`: the model, in OWASP Threat Dragon 2.x
  format
- `note-from-colleague.txt`: their covering note

Answer three questions about the draft:

1. Which data flow crosses the public internet unencrypted, is in
   scope, and has no threats recorded against it?
2. Which STRIDE category does the model never use, anywhere?
3. How many threats in the model are both `High` severity and still
   `Open`?

## The flag

    CORVANE{flow-name_category_number}

Write the flow's name in lowercase with hyphens for spaces, the
STRIDE category as one lowercase word, and the number in digits.
For example, `CORVANE{manifest-upload_spoofing_2}` (that one's
wrong). Check it from the `corvane-lab` folder:

```bash
python3 tools/check_flag.py 09 'CORVANE{...}'
```

## Then write it up

Write your colleague a review in five sentences or fewer: the two
gaps, one threat for each that they should add (title, STRIDE
category, severity and a mitigation), and anything about the
out-of-scope decisions that you'd question.

## Rules

- Copy `files/` into Kali and work there.
- Don't run anything against the lab for this challenge.
