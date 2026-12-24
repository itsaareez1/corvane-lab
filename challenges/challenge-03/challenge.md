# Range Challenge 3: Wiretap

**Chapter:** 3, Networking Fundamentals for Security Professionals
**Difficulty:** Starter
**Needs:** Wireshark or tshark (in the lab's Kali container), and
the file `wiretap.pcap` in this folder

## The brief

Corvane's DMZ monitoring tap recorded a few seconds of traffic. In
it, a service account uploads something to web01. The team swears
the upload is "secure, because it needs a password".

Open `wiretap.pcap`. Find the request that carries a password, and
recover it. The password is your flag.

## The flag

The password has the form `CORVANE{...}`. Check it from the
`corvane-lab` folder:

```bash
python3 tools/check_flag.py 03 'CORVANE{...}'
```

## Rules

Work from the capture only. The answer isn't anywhere else in the
repository, and you don't need the lab running.

## After you solve it

Look at web01's answer to that request. The upload failed, but the password had already crossed the network.

Write two sentences for Corvane's team: why "it needs a password"
isn't the same as "it's encrypted", and what they should change.
