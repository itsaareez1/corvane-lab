# Chapter 25: Windows LAPS. Prepares the directory, lets the machines
# in one OU store their own local admin password there, says who may
# read it, and does the same for the restore-mode password of the
# domain controllers.
param([string]$Ou = 'Servers', [string]$Readers = 'Server-Admins')
$ErrorActionPreference = 'Stop'
$dom = Get-ADDomain
$dn = (Get-ADOrganizationalUnit -Filter "Name -eq '$Ou'").DistinguishedName
Update-LapsADSchema -Confirm:$false
Set-LapsADComputerSelfPermission -Identity $dn | Out-Null
Set-LapsADReadPasswordPermission -Identity $dn `
  -AllowedPrincipals "$($dom.NetBIOSName)\$Readers" | Out-Null
$k = 'HKLM\Software\Microsoft\Windows\CurrentVersion\Policies\LAPS'
$link = @{ 'LAPS' = $dn
           'LAPS for domain controllers' = $dom.DomainControllersContainer }
foreach ($p in $link.Keys) {
  if (-not (Get-GPO $p -EA SilentlyContinue)) {
    New-GPO $p | Out-Null
    New-GPLink -Name $p -Target $link[$p] | Out-Null
  }
  # 2 = store in Active Directory; 4 = letters, digits and symbols
  $set = @{ BackupDirectory = 2; PasswordAgeDays = 30
            PasswordLength = 20; PasswordComplexity = 4
            ADPasswordEncryptionEnabled = 1 }
  if ($p -like '*controllers') { $set.ADBackupDSRMPassword = 1 }
  foreach ($n in $set.Keys) {
    Set-GPRegistryValue $p -Key $k -ValueName $n -Type DWord `
      -Value $set[$n] | Out-Null
  }
}
gpupdate /target:computer /force | Out-Null
Invoke-LapsPolicyProcessing
"LAPS is ready for $dn and the domain controllers"
