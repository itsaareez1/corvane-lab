#!/usr/bin/env python3
"""Check a Corvane Range flag without revealing the answer.

Usage:
    python3 tools/check_flag.py <challenge-number> '<flag>'

Example:
    python3 tools/check_flag.py 00 'CORVANE{example}'

The repository stores only a SHA-256 hash of each correct flag. This
is a self-check for learners, not a secure scoring system.
"""

import hashlib
import sys

FLAG_HASHES = {
    "00": "b185829a9ccbe5f51096f25cfa34704f5891b44a7fd8111c9c69ab6e0508d93f",
    "02": "5f46cdd06a645f3c5a972b6eccf521cb357c6699ad22f03273446d60e767fa26",
    "03": "a208e7b88576efd9faee14d48185c05a2dd0316c0f8372972dabb54aeb069fd8",
    "04": "d2b405848436f21f97f95bb549e6e205d50f84dcc78cbdf07c9fb0a803f67bfe",
    "05": "a1ca1ed63cb8f77f1f49ffc8f5710f0a20f2cb0b177416a2d2a08fb55c94af03",
    "06": "35df2c03dc2ea3b90655efcc26666184436b7c93386b091cb9697f974969ff79",
    "07": "8a2ea206d97d9b5fc41cf8851f361f893cc865dbe5a19d6fc808a06dccb22d22",
    "08": "37f853739ed870ddf6cd45efaa648f399e9295fd86f10ddd3d7175b8284e9a14",
    "09": "b4da366f72adc1539f788429526a495f39cabf498e6a201c7a9d07ae1073524a",
    "10": "9afd207787562fbfa3fe87b2fcdaa33efd1bd30a9643680378198d9c755340ee",
    "11": "ad55e7452cfeb00f238159ca76ff39d7ef9d4894e05a0cb5b29a935976475263",
    "12": "721b4a68a276b13331a47881d9aaa9313c5d1b01aee8cfc877fe40e0456bbef6",
    "13": "16371696722bf823e6f64e7cccec996ca373f318e64ba685e71afa972f51f949",
    "14": "cfc2a3a1f239537197c98f0d46751f2047f5be22f05425d2d952b8201c294d90",
    "15": "45d901d4b873aef8b4fbb50befa7555b399cea0c94be777f64ca4bdd429e0780",
    "16": "f3f756ab891f0d70726a6f4f42e10442aa6cfd48c0a6f9d28af6a4ed55a9d9d1",
    "17": "aa7fcaa0ec06e702db5090c0727bd6e2b6ee6daf9d695bee9afa63d211f78668",
    "18": "f815382ea48bccbbfe9b388525b432cf7fbff3277caa8d8a04bf00474a2d58eb",
    "19": "da01edab10031dce12a777afc7aad3aad7726410e2693d4e348470e3c60af91d",
    "20": "2268ef8fae0600ec072deca155027e894fa9b7b816f3b46575b211d7c531ac5a",
    "21": "c5d8ac8d4bc57c7cfef5341482a34096c9b4450c6b344330fa137c5800cfcb96",
    "22": "dbba277a73e73470617ec997ec611ee4f226072a06f10a02711b456d9a3b2572",
    "23": "39afa7cae2b77d722b1924b120707fe8a4b804756e15c9a4d6b3e3d578b05295",
    "24": "29537a334a9bfb7887d7c62cc559fbcf17df1aa8ce5c69ec2b00e7fc28e9a492",
    "25": "91dd32e378192b8926bc4c8eea25f3fbd30f5502cad49d32f8b1659385fed35f",
    "26": "24d982271bce562788b31a44df3db669c4a04c928320209cceb623cbd91c8957",
    "27": "fecb460d3d5c5c9b671dae3c2da9ea0d50c3cb3cfb13d8b2bb59630dd082c349",
    "28": "52348af44dabf4c712799a33d847cc14ed9ce6396aa6fa03fd254ef6f84b4652",
    "29": "5893f33d31ab234a712ea962813182c6e0257be583557de0fbb7b92a17d67926",
    "30": "f759d34ce5494a3e885bed5a98e658a33d31c7a5f6c181d33eaab4fe6ffca2de",
    "31": "9772a377bc1d2cdddfaf73dfd335d1c2f11d3200589b044384fb115136ae310f",
    "32": "2728bfe827ed25a93b8345711d761296805b0feeb8ec9e532253c6810618397b",
    "33": "a01990b31dadbff04bbcfb5d94900f75b8c245f6b9835151ffa694da877dc4f8",
    "34": "5b3d001f2d1aaa865f56a4cf22f03e184bb5d6cfb4c7da7522ca58644ca6609c",
    "35": "ce9d96f717de5e2f1f7bfd821fe28bee9cab04a7bb5d688536e776949c231ce4",
    "36": "7e1fabb9ce1c3718b3f3361d5ac8b5f21d221180b17d80de1c3156e5c26b95ac",
    "37": "690f20bb42b94f05de5585007ac09ebb806282012c0bf40e6d74651126343bb3",
    "38": "97f67f223d0437c48eee6a2d9734608e7fe4e9fc8b0b8a9ef4e14b4f3ed61e09",
    "39": "86662d611fba0494a1d3f0347aa25f13853549cb0b83eed798643ae6cbef3aed",
    "40": "2e268e1ee19f764cdade1d5bbe5ab7001ccda3185dd46ad8567c62b9650fc6aa",
    "41": "0ea0c473ed536e939946f06f366e449e91d42c4481ea8c812e1ca04db608f188",
    "42": "35df2c03dc2ea3b90655efcc26666184436b7c93386b091cb9697f974969ff79",
    "43": "2371ebd36f8084242c43362c83658a845c7774a36be72cc6687ea6c2d0b94f4a",
}


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    challenge, flag = sys.argv[1].zfill(2), sys.argv[2].strip()
    expected = FLAG_HASHES.get(challenge)
    if expected is None:
        print(f"Unknown challenge: {challenge}")
        return 2
    if not flag.startswith("CORVANE{") or not flag.endswith("}"):
        print("Flags look like CORVANE{some_words}. Check the format.")
        return 1
    digest = hashlib.sha256(flag.encode("utf-8")).hexdigest()
    if digest == expected:
        print(f"Correct! Challenge {challenge} solved.")
        return 0
    print("Not quite. Re-read the challenge and try again.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
