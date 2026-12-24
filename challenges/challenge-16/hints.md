# Range Challenge 16: Hints

Read one at a time, and only when you're stuck.

1. Start with Table 16-7 in Chapter 16. Every token that should be
   refused breaks exactly one rule in that table.
2. `jwt.py decode` from your Chapter 16 folder reads any of these
   tokens. Read all twelve headers first: three of them stand out.
3. Times in the claims are seconds since 1970. Turn `presented_at`
   into the same, for example with `date -u -d 2027-03-05T08:26:12Z +%s`
   in Kali, and compare it with `exp`, allowing the 300 seconds of skew.
4. To check an `RS256` signature you need the public key from
   `jwks.json`. In Kali, Python's `cryptography` package can build it
   from `n` and `e` (`rsa.RSAPublicNumbers(e, n).public_key()`) and
   check a signature with `key.verify(sig, data, padding.PKCS1v15(),
   hashes.SHA256())`, where `data` is the first two parts of the token,
   dot included, as bytes.
5. A token can be signed correctly and still not be for Timesheets, or
   not be from Corvane's tenant, or not be from *this* sign-in.
6. Not every old-looking token is too old.
