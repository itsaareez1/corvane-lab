# Chapter 24: the settings that need an administrator, as facts.
# Marta runs it. One key=value line per setting; no opinions.
$ErrorActionPreference = 'SilentlyContinue'
function Reg($Path, $Name) {
    $v = (Get-ItemProperty "HKLM:\$Path").$Name
    if ($null -eq $v) { '(not set)' } else { $v }
}
$inf = "$env:TEMP\ch24-secpol.inf"
secedit.exe /export /areas SECURITYPOLICY /cfg $inf | Out-Null
$sec = @{}
foreach ($l in Get-Content $inf) {
    if ($l -match '^(\w+) = (.*)$') { $sec[$Matches[1]] = $Matches[2] }
}
Remove-Item $inf
$pol = 'SOFTWARE\Policies\Microsoft\Windows'
$sys = 'SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System'
$aud = @{}
auditpol.exe /get /category:* /r | ConvertFrom-Csv |
    ForEach-Object { $aud[$_.Subcategory] = $_.'Inclusion Setting' }

"host=$env:COMPUTERNAME"
"date=$(Get-Date -Format yyyy-MM-dd)"
"password.min_length=$($sec.MinimumPasswordLength)"
"password.lockout_threshold=$($sec.LockoutBadCount)"
$adm = Get-LocalGroupMember Administrators |
    ForEach-Object { $_.Name -replace '^.*\\' }
"accounts.administrator_names=$($adm -join ',')"
"accounts.administrators=$(@($adm).Count)"
"logon.autologon=$(if ((Reg ('SOFTWARE\Microsoft\Windows NT\' +
    'CurrentVersion\Winlogon') AutoAdminLogon) -eq 1) { 'on' } else {
    'off' })"
"uac.enabled=$(Reg $sys EnableLUA)"
"installer.always_elevated=$(if ((Reg "$pol\Installer" `
    AlwaysInstallElevated) -eq 1) { 'on' } else { 'off' })"
# Not the setting, and not the log: ask the running process itself.
# 61 is "protection information"; 0x41 is "protected, for LSA".
Add-Type -Namespace Win32 -Name Proc -MemberDefinition @'
[DllImport("kernel32.dll")]
public static extern IntPtr OpenProcess(uint access, bool inherit,
    int id);
[DllImport("ntdll.dll")]
public static extern int NtQueryInformationProcess(IntPtr process,
    int what, ref byte answer, int size, out int used);
'@
$level = [byte]0; $used = 0
$h = [Win32.Proc]::OpenProcess(0x1000, $false, (Get-Process lsass).Id)
[void][Win32.Proc]::NtQueryInformationProcess($h, 61, [ref]$level, 1,
    [ref]$used)
"lsass.protected=$(if ($level -eq 0x41) { 'yes' } else { 'no' })"
$dg = Get-CimInstance -Namespace root\Microsoft\Windows\DeviceGuard `
    Win32_DeviceGuard
"credential_guard.running=$(if ($dg.SecurityServicesRunning -contains 1) {
    'yes' } else { 'no' })"
$smb = Get-SmbServerConfiguration
# Is the Print Spooler listening for other computers?
$spool = (Get-Process spoolsv).Id
"spooler.remote=$(if ($spool -and (Get-NetTCPConnection -State Listen |
    Where-Object OwningProcess -eq $spool)) { 'on' } else { 'off' })"
"smb.v1=$($smb.EnableSMB1Protocol)"
"smb.signing_required=$($smb.RequireSecuritySignature)"
"audit.logon=$($aud['Logon'])"
"audit.process_creation=$($aud['Process Creation'])"
"audit.command_line=$(Reg "$sys\Audit" `
    ProcessCreationIncludeCmdLine_Enabled)"
"powershell.script_block_log=$(Reg `
    "$pol\PowerShell\ScriptBlockLogging" EnableScriptBlockLogging)"
$fwd = Reg "$pol\EventLog\EventForwarding\SubscriptionManager" 1
$to = $fwd -replace '^Server=https?://([^.:/]+).*$', '$1'
"log.forward_to=$to"
"firewall.profiles_on=$(@(Get-NetFirewallProfile |
    Where-Object Enabled -eq 'True').Count)"
$mp = Get-MpPreference
"defender.realtime=$(-not $mp.DisableRealtimeMonitoring)"
$ex = @($mp.ExclusionPath) + $mp.ExclusionProcess +
    $mp.ExclusionExtension | Where-Object { $_ }
"defender.exclusions=$(if ($ex) { $ex -join ',' } else { 'none' })"
"defender.tamper=$((Get-MpComputerStatus).IsTamperProtected)"
# Corvane's own services that run as LocalSystem
$own = 0
foreach ($k in Get-ChildItem HKLM:\SYSTEM\CurrentControlSet\Services) {
    $p = Get-ItemProperty $k.PSPath
    if ($k.PSChildName -like 'Corvane*' -and
        $p.ObjectName -eq 'LocalSystem') { $own++ }
}
"services.own_software_as_system=$own"
