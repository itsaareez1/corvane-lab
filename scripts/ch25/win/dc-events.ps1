# Chapter 25: what this domain controller logged in the last hours
# that somebody should look at. Reads only; an administrator runs it.
param([int]$Hours = 8)
$since = (Get-Date).AddHours(-$Hours)
function Ev($log, $id) {
  Get-WinEvent -FilterHashtable @{ LogName = $log; Id = $id
    StartTime = $since } -ErrorAction SilentlyContinue |
    ForEach-Object {
      $f = @{ Id = $_.Id; Time = $_.TimeCreated }
      foreach ($d in ([xml]$_.ToXml()).Event.EventData.Data) {
        $f[$d.Name] = $d.'#text' }
      [pscustomobject]$f
    }
}
'Changes to groups that rule the domain'
$verb = @{ 4728 = 'added to'; 4729 = 'taken out of'; 4732 = 'added to'
           4733 = 'taken out of'; 4756 = 'added to'
           4757 = 'taken out of' }
Ev Security (4728, 4729, 4732, 4733, 4756, 4757) |
  Where-Object TargetUserName -match 'Admins|Operators|Protected|Entra' |
  Sort-Object Time | ForEach-Object {
    $m = ($_.MemberName -split ',')[0] -replace '^CN='
    "  $m $($verb[$_.Id]) $($_.TargetUserName)"
  }
'Service tickets by encryption type'
$t = @{ '0x17' = 'RC4 (old)'; '0x12' = 'AES-256'; '0x11' = 'AES-128' }
Ev Security 4769 | Group-Object TicketEncryptionType | ForEach-Object {
  "  $($_.Count) x $(if ($t[$_.Name]) { $t[$_.Name] } else { $_.Name })"
}
'Logons with NTLM: account, from'
Ev Security 4776 | Group-Object TargetUserName, Workstation |
  ForEach-Object { "  $($_.Count) x $($_.Name)" }
'RC4 warnings from the Kerberos service (System log, 201 to 209)'
$k = @(Get-WinEvent -FilterHashtable @{ LogName = 'System'
  ProviderName = 'Microsoft-Windows-Kerberos-Key-Distribution-Center',
    'KDCSVC'; StartTime = $since } -EA SilentlyContinue |
  Where-Object Id -in (201..209))
"  $($k.Count) events" + $(if ($k) { ': ' +
  (($k.Id | Sort-Object -Unique) -join ', ') })
