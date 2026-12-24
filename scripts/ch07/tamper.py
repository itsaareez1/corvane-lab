"""tamper.py: change encrypted data without the key.
AES-CTR hides the message but doesn't protect it. AES-GCM does both.
"""
import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import (
    Cipher, algorithms, modes)
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

key = os.urandom(32)
nonce = os.urandom(16)
message = b"PAY carrier=velox amount=0100.00"

# --- AES-CTR: encryption only ---
enc = Cipher(algorithms.AES(key), modes.CTR(nonce)).encryptor()
ct = bytearray(enc.update(message) + enc.finalize())
print("ciphertext :", ct.hex())

# The attacker knows the format, so knows byte 25 is the "0" in
# "0100.00". XOR it with ("0" XOR "9") to turn it into a "9".
pos = message.index(b"0100")
ct[pos] ^= ord("0") ^ ord("9")

dec = Cipher(algorithms.AES(key), modes.CTR(nonce)).decryptor()
print("CTR decrypts:", dec.update(bytes(ct)) + dec.finalize())

# --- AES-GCM: encryption plus an authentication tag ---
aes = AESGCM(key)
gcm_nonce = os.urandom(12)
ct = bytearray(aes.encrypt(gcm_nonce, message, None))
ct[pos] ^= ord("0") ^ ord("9")
try:
    print("GCM decrypts:", aes.decrypt(gcm_nonce, bytes(ct), None))
except InvalidTag:
    print("GCM decrypts: InvalidTag, message rejected")
