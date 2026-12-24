# Chapter 25, Windows lab, step 1: turn this evaluation server into the
# first domain controller of the domain in a domain file. Run as
# administrator from C:\Lab. The server restarts once.
param([string]$File = 'C:\Lab\domain.json')
$d = Get-Content $File -Raw -Encoding UTF8 | ConvertFrom-Json
Install-WindowsFeature AD-Domain-Services, DNS, GPMC `
  -IncludeManagementTools | Out-Null
$chars = [guid]::NewGuid().Guid + 'Aa1!'     # recovery mode, unused
Install-ADDSForest -DomainName $d.domain `
  -DomainNetbiosName $d.netbios -InstallDns -Force -NoRebootOnCompletion `
  -SafeModeAdministratorPassword (
    ConvertTo-SecureString $chars -AsPlainText -Force) |
  Select-Object Status, RebootRequired
Restart-Computer -Force
