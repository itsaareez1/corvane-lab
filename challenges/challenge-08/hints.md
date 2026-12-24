# Hints for Range Challenge 8

Try each hint only after you've been stuck for 15 minutes.

1. Start with the manifest. Chapter 8 shows how to check one with
   `sha256sum -c`. Run it from the folder the manifest was made in.

2. Every time in the logs ends in `Z` or `+00:00`: that's UTC. The
   rules of engagement are in Port Halden time, which is UTC+1 in
   December. Convert before you compare. Then look at the log files'
   names, which `logrun` builds from the time it started.

3. Don't trust the freelancer's logs for the time of the Hydra run.
   sftp01 kept its own log. Search it for the account Hydra was
   guessing and for the word `Maxstartups`.
