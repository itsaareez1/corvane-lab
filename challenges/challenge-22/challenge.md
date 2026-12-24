# Range Challenge 22: The Agency's Workflows

**Briefing.** Harbourlight wants to bring its standard workflows to
Corvane: twelve of them, from other clients' projects, for tests,
changelogs, release notes, version banners and notifications. Each has
a repository secret, `NOTIFY_TOKEN`, for the team's chat. Priya has
already decided one thing: a protection rule on every branch will
refuse any push that changes `.github/` or `ci/`, unless she approves
it. (Without that rule, all twelve fall to section 22.6's direct
pipeline poisoning, and there's nothing left to decide.) Her question:
"With that rule in place, which of these would still give
`NOTIFY_TOKEN` to someone who can push a branch or open a pull
request?"

**You have:**

- `workflows/w01.yml` to `workflows/w12.yml`: the twelve workflows.
  Eleven run on a push to any branch, and `w04` on a pull request to
  `main`.
- `ci/notify.sh`: the notifier several of them call. It's protected,
  like everything under `ci/`.
- `hints.md`: hints, if you get stuck. Read one at a time.

**What the outsider controls:** the name of their branch, their
commit messages, the title and text of their pull request, and every
file in their branch outside `.github/` and `ci/` (the tests, the
`VERSION` file, the code). Not the workflows, not `ci/notify.sh`, and
not `main`.

**Your task:**

1. Read each workflow and decide whether the outsider can get
   `NOTIFY_TOKEN`'s value out of it: by making a job that holds the
   token run a command of theirs, or because the workflow shows the
   token in a form they can read. The job logs are readable by anyone
   who can read the repository.
2. The flag is the IDs of the workflows that would, in order, joined
   by hyphens: `CORVANE{w98-w99}` (that example is wrong). Check it
   with `python3 tools/check_flag.py 22 'CORVANE{...}'`.
3. For each one you'd send back, write what the outsider controls in
   it, what they'd do, and the fix. For each one that holds, write one
   line on why.

Decide them by reading. Don't run them on Corvane's runner, or on any
runner that holds a real secret. If you want to check an idea, the
expressions in `${{ }}` are pasted into the script before the shell
sees it, so you can paste a value in by hand and run the line in a
shell on your own Kali, with a made-up `NOTIFY_TOKEN` exported.
