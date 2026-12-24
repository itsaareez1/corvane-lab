# CHG-0455, second round: the helpdesk's full control over the Staff
# OU becomes what the job needs: reset a password, unlock an account
# and make the user choose a new password at the next logon.
$ErrorActionPreference = 'Stop'
$dom = Get-ADDomain
$dn = (Get-ADOrganizationalUnit -Filter "Name -eq 'Staff'"
  ).DistinguishedName
$sid = (Get-ADGroup 'IT-Helpdesk').SID
$user = [guid]'bf967aba-0de6-11d0-a285-00aa003049e2'
$acl = Get-Acl "AD:\$dn"
$acl.PurgeAccessRules(
  [Security.Principal.NTAccount]"$($dom.NetBIOSName)\IT-Helpdesk")
foreach ($r in @(
    ('ExtendedRight', '00299570-246d-11d0-a768-00aa006e0529'),
    ('WriteProperty', '28630ebf-41d5-11d1-a9c1-0000f80367c1'),
    ('WriteProperty', 'bf967a0a-0de6-11d0-a285-00aa003049e2'))) {
  $acl.AddAccessRule(
    [DirectoryServices.ActiveDirectoryAccessRule]::new($sid, $r[0],
      'Allow', [guid]$r[1], 'Descendents', $user))
}
Set-Acl "AD:\$dn" $acl
'the helpdesk can reset, unlock and force a change, nothing else'
