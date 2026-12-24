# Chapter 25: the settings on a domain controller that the directory
# doesn't show. Reads only; an administrator runs it.
$ErrorActionPreference = 'SilentlyContinue'
function Reg($k, $n) {
  $v = (Get-ItemProperty "HKLM:\$k" $n).$n
  if ($null -eq $v) { 'not set' } else { "$v" }
}
$ntds = 'SYSTEM\CurrentControlSet\Services\NTDS\Parameters'
$lsa = 'SYSTEM\CurrentControlSet\Control\Lsa'
$d = Get-ADDomain; $f = Get-ADForest
[ordered]@{
  'domain, forest level' = "$($d.DomainMode), $($f.ForestMode)"
  'LDAP signing (2 = required)' = Reg $ntds LDAPServerIntegrity
  'LDAP signing enforced' = Reg $ntds LDAPServerEnforceIntegrity
  'LDAP channel binding' = Reg $ntds LdapEnforceChannelBinding
  'NTLM level (5 = v2 only)' = Reg $lsa LmCompatibilityLevel
  'SMB signing required' =
    (Get-SmbServerConfiguration).RequireSecuritySignature
  'SMB version 1' = (Get-SmbServerConfiguration).EnableSMB1Protocol
  'Print Spooler' = (Get-Service Spooler).Status
  'Recycle Bin' = if ((Get-ADOptionalFeature `
    'Recycle Bin Feature').EnabledScopes) { 'on' } else { 'off' }
} | ForEach-Object { $_.GetEnumerator() } |
  ForEach-Object { '{0,-28} {1}' -f $_.Key, $_.Value }
