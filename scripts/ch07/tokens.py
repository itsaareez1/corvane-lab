"""tokens.py: why random is not secrets.
A password-reset token generated with random, seeded with the time,
can be recreated by anyone who can guess the time.
"""
import random
import secrets
import time


def weak_token(seed):
    rng = random.Random(seed)       # what a careless developer did
    return "".join(rng.choice("0123456789abcdef") for _ in range(16))


issued_at = int(time.time())
token = weak_token(issued_at)
print("server sent the reset token:", token)

# The attacker requested a reset for the victim's account, so they
# know the time to within a minute either way. They try every second.
for tries, guess in enumerate(range(issued_at - 60, issued_at + 61),
                              start=1):
    if weak_token(guess) == token:
        print(f"attacker recreated it after {tries} guesses "
              f"(seed {guess})")
        break

print("secrets.token_hex(16):    ", secrets.token_hex(16))
