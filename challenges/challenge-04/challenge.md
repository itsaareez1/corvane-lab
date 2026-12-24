# Range Challenge 4: Carrier Access

**Chapter:** 4, Linux for Penetration Testers
**Difficulty:** Starter
**Needs:** The lab running, with `sftp01` in its original state

## The brief

Velox Freight, one of Corvane's carriers, uploads delivery manifests
to `sftp01` (10.10.20.22). For this test, Daniel has given you
Velox's own login so you can see what a carrier can do:

- Username: `carrier-velox`
- Password: `Velox2026!`

Corvane believes carriers can only drop files in a folder. Log in
from Kali as Velox and find out whether that's true. The proof
Daniel wants is the contents of `/root/flag.txt`, which only root
should be able to read.

## The flag

The file contains a flag of the form `CORVANE{...}`. Check it from
the `corvane-lab` folder:

```bash
python3 tools/check_flag.py 04 'CORVANE{...}'
```

## Rules

- Work from a shell on `sftp01` as `carrier-velox`, reached over SSH
  from Kali. Don't use `docker exec`: a real carrier can't.
- Don't read the lab's build files. The flag is in them, encoded,
  and reading them teaches you nothing.
- If you've already hardened `sftp01`, reset it first:

  ```bash
  cd lab
  docker compose up -d --force-recreate sftp01
  ```

## After you solve it

There are at least two ways in. Write one sentence for each that
tells Corvane what to change so it stops working.
