# Range Challenge 29: Twelve at the Door

Leif, who runs Frostline's IT, wrote down three wishes for the new
cluster:

1. Images come only from our own registry, `registry.frostline.example`.
2. Never the tag `latest`.
3. No pod gets at the machine underneath: not privileged, no folders of
   the node.

`door.yaml` is what Leif made of them. `pods/` holds twelve pods that
somebody wants to start.

**Your task:** some pods break a wish and are let in all the same.
Which ones?

**Flag:** their names without the numbers, in order, joined by hyphens,
for example `CORVANE{web-driver}` (that example is wrong).

    python3 tools/check_flag.py 29 'CORVANE{...}'

Judge by the three wishes only. Some pods are ugly and break none.
Everything can be solved by reading. If you want to ask a real cluster,
use the chapter's lab and `kubectl apply --dry-run=server`.

Then write Leif the corrected `door.yaml`.
