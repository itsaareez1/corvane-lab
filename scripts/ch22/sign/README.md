Chapter 22, section 22.7: cosign with a key of your own and nothing
else. signing-config.json lists no services, so cosign signs without
asking Sigstore's public servers (no transparency log, no timestamp);
trusted-root.json trusts no log or authority, so cosign verifies
against your public key alone. Fine for learning in the lab; in
production, use Sigstore's transparency log or your own.
