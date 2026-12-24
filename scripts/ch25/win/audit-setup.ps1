# Chapter 25: what a domain controller has to log before anybody can
# see the things this chapter worries about. One policy, linked to the
# Domain Controllers OU, and applied here at once.
$ErrorActionPreference = 'Stop'
$dom = Get-ADDomain
foreach ($s in 'Kerberos Authentication Service',
    'Kerberos Service Ticket Operations', 'Credential Validation',
    'User Account Management', 'Security Group Management',
    'Computer Account Management', 'Directory Service Changes',
    'Directory Service Access', 'Certification Services') {
  auditpol /set /subcategory:"$s" /success:enable /failure:enable |
    Out-Null
}
$p = 'Domain Controller Logging'
if (-not (Get-GPO $p -EA SilentlyContinue)) { New-GPO $p | Out-Null }
$lsa = 'HKLM\System\CurrentControlSet\Control\Lsa\MSV1_0'
$log = 'HKLM\System\CurrentControlSet\Services\Netlogon\Parameters'
# 2 = log NTLM use by every account; 7 = log it on the whole domain.
Set-GPRegistryValue $p -Key $lsa -ValueName AuditReceivingNTLMTraffic `
  -Type DWord -Value 2 | Out-Null
Set-GPRegistryValue $p -Key $log -ValueName AuditNTLMInDomain `
  -Type DWord -Value 7 | Out-Null
New-GPLink -Name $p -Target $dom.DomainControllersContainer `
  -EA SilentlyContinue | Out-Null
gpupdate /target:computer /force | Out-Null
'logging is on'
