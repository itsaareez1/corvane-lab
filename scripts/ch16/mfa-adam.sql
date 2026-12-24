-- Chapter 16: what Priya did on the test copy this morning. It turns
-- on MFA for Adam's test account, with a secret she shared with the
-- tester. LAB ONLY: this secret is published with the book.
UPDATE users SET totp_secret = 'O4NJ5HHEJE77Q5TMNNKAHBT2B7QRP6H4'
 WHERE email = 'adam.user@pentest-a.example';
SELECT id, email, totp_secret IS NOT NULL AS mfa FROM users
 WHERE email = 'adam.user@pentest-a.example';
