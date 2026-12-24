# Hints for Range Challenge 9

Try each hint only after you've been stuck for 15 minutes.

1. The model's elements are in `.detail.diagrams[0].cells`. Data
   flows have `"shape": "flow"`. Each one's properties, including
   `isPublicNetwork`, `isEncrypted`, `outOfScope` and `threats`,
   are under `.data`.

2. Threats live inside the element they belong to, in
   `.data.threats`. To see every threat at once, collect them from
   all cells: `[.detail.diagrams[].cells[].data.threats[]?]`. Then
   look at the `type`, `severity` and `status` fields.

3. Count the six STRIDE categories one by one, or let `jq` do it:
   `group_by(.type) | map({type: .[0].type, n: length})`. Whatever
   isn't in the list is your answer. Remember what happened between
   Nordfrakt and the freelancer in Chapter 8: who could prove what?
