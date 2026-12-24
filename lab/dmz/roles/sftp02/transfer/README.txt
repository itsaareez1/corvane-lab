sftp02 migration - working notes (IT Operations)

1. Carrier folders are copied here from sftp01 every 15 minutes by
   svc-transfer. Read-only share, so nobody edits them by mistake.
2. Carrier accounts are in the LDAP directory on this server
   (ou=carriers). sftp01 will use it too after the cut-over.
3. Cut-over planned for the weekend of 20 February 2027.
4. Remove the Samba shares after the cut-over!
