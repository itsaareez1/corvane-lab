# Marta's change CHG-0455 on a Windows domain controller: the same
# steps as marta-fix.py, plus the certificate template. LAB ONLY: new
# service passwords are random and thrown away.
$ErrorActionPreference = 'Stop'
Import-Module ActiveDirectory, GroupPolicy
$dom = Get-ADDomain
function New-Secret {
  $b = New-Object byte[] 24
  [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b)
  ConvertTo-SecureString ([Convert]::ToBase64String($b) + '-Aa1') `
    -AsPlainText -Force
}
# D01, D02
Remove-ADGroupMember 'Domain Admins' -Confirm:$false `
  -Members mlindqvist, adm-ostrand, adm-tidewell, svc-backup
# D03
Add-ADGroupMember 'Protected Users' adm-mlindqvist, adm-nfoss
# D05: on this new domain only the two supplier accounts are known to
# be unused; a real one has dates to search by.
Disable-ADAccount adm-ostrand
Disable-ADAccount adm-tidewell
# D06, D07, D08, D12
foreach ($n in 'svc-wms', 'svc-sql', 'svc-backup', 'svc-print',
    'svc-entra', 'kiosk-wh1') {
  Set-ADAccountPassword $n -Reset -NewPassword (New-Secret)
}
Set-ADAccountControl svc-print -DoesNotRequirePreAuth $false `
  -TrustedToAuthForDelegation $false
Set-ADUser kiosk-wh1 -Description 'Shared kiosk login, Warehouse 1'
# D09, D10, D13
Set-ADDefaultDomainPasswordPolicy $dom -MinPasswordLength 14 `
  -LockoutThreshold 10 -LockoutDuration 00:15:00 `
  -LockoutObservationWindow 00:15:00
Set-ADDomain $dom -Replace @{'ms-DS-MachineAccountQuota' = 0}
# D11
Set-ADAccountControl 'WMS01$' -TrustedForDelegation $false
# D14: Entra-Sync gets the Domain Admins group's access list.
$top = Get-Acl "AD:\$((Get-ADGroup 'Domain Admins').DistinguishedName)"
Set-Acl "AD:\$((Get-ADGroup 'Entra-Sync').DistinguishedName)" $top
# D15
Set-GPPermission -Name 'Server Baseline' -TargetName Server-Admins `
  -TargetType Group -PermissionLevel None -Replace | Out-Null
# D17
Disable-ADAccount 'SQL02$'; Disable-ADAccount 'PC-008$'
Disable-ADAccount 'PC-022$'
# F105: the requester no longer names the subject, a manager approves.
$conf = (Get-ADRootDSE).configurationNamingContext
$t = "CN=RemoteAccess,CN=Certificate Templates," +
  "CN=Public Key Services,CN=Services,$conf"
if (Get-ADObject -Filter "distinguishedName -eq '$t'" -SearchBase $conf) {
  Set-ADObject $t -Replace @{
    'msPKI-Certificate-Name-Flag' = [int]-2113929216
    'msPKI-Enrollment-Flag' = 2; 'msPKI-Template-Minor-Revision' = 1 }
}
'CHG-0455 done'
