# corvane-inv

A small network inventory and SSH log tool, written for Chapter 6 of
*The Complete Ethical Hacking & Penetration Testing Handbook*.

## Setup

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

## Use

```bash
python inv.py scan 10.10.20.0/24 --ports 22,80,443,3000
python inv.py --format csv logs auth.log
```

`scan` only scans networks listed in `scope.txt`. Edit it only for
networks you have written permission to test.

## Tests

```bash
pip install pytest
python -m pytest -q
```
