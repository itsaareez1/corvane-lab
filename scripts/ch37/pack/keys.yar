rule private_key_file
{
    meta:
        description = "A file that begins like a private key"
        author = "Corvane security team"
        date = "2027-06-03"
    strings:
        $begin = /-----BEGIN (OPENSSH|RSA|EC|DSA) PRIVATE KEY-----/
    condition:
        $begin at 0
}
