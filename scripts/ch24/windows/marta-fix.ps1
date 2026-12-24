# Chapter 24: Marta's changes on app01 under CHG-0454. Run as
# administrator, then restart. Each block is one finding.
$ErrorActionPreference = 'Stop'
$new = 'C:\Program Files\Corvane Apps\Label Station'
$g = (Get-LocalGroup Dispatch).SID.Value
Stop-Service CorvaneLabel, CorvaneScale

# F92: a folder users can't write to, a quoted path, and no SYSTEM.
# NT SERVICE\<name> is an account that exists only for the service.
New-Item -ItemType Directory $new -Force | Out-Null
Copy-Item 'C:\Corvane Apps\Label Station\*' $new
foreach ($s in @('CorvaneLabel', 'labelsvc'),
    @('CorvaneScale', 'scalesvc')) {
    Set-ItemProperty `
        "HKLM:\SYSTEM\CurrentControlSet\Services\$($s[0])" `
        ImagePath "`"$new\$($s[1]).exe`""
    sc.exe config $s[0] obj= "NT SERVICE\$($s[0])" | Out-Null
    # Services get SeImpersonatePrivilege unless you list what they need
    sc.exe privs $s[0] SeChangeNotifyPrivilege | Out-Null
}
Remove-Item 'C:\Corvane Apps' -Recurse -Force

# F93: Dispatch may query, start and stop, and nothing else
$base = 'D:(A;;CCLCSWRPWPDTLOCRRC;;;SY)' +
    '(A;;CCDCLCSWRPWPDTLOCRSDRCWDWO;;;BA)' +
    '(A;;CCLCSWLOCRRC;;;IU)(A;;CCLCSWLOCRRC;;;SU)'
sc.exe sdset CorvaneScale "$base(A;;CCLCSWRPWPLOCRRC;;;$g)" |
    Out-Null

# F94: installers need an administrator again
$inst = 'SOFTWARE\Policies\Microsoft\Windows\Installer'
Remove-ItemProperty "HKLM:\$inst" AlwaysInstallElevated
$sid = (Get-LocalUser pt-audit).SID.Value
if (Test-Path "Registry::HKU\$sid") {
    reg.exe delete "HKU\$sid\$inst" /v AlwaysInstallElevated /f |
        Out-Null
} else {
    reg.exe load HKU\pt C:\Users\pt-audit\NTUSER.DAT | Out-Null
    reg.exe delete "HKU\pt\$inst" /v AlwaysInstallElevated /f |
        Out-Null
    [gc]::Collect(); Start-Sleep 1
    reg.exe unload HKU\pt | Out-Null
}

# F95: no autologon, a new password nobody knows, not an administrator
$wl = 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon'
Set-ItemProperty $wl AutoAdminLogon '0'
Remove-ItemProperty $wl DefaultPassword
$b = New-Object byte[] 24
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b)
$p = ConvertTo-SecureString ([Convert]::ToBase64String($b) + 'aA1!') `
    -AsPlainText -Force
Set-LocalUser svc-label -Password $p
Remove-LocalGroupMember Administrators svc-label

# F96: no exclusion
Remove-MpPreference -ExclusionPath 'C:\Corvane Apps'

# F97: the rest of the build standard
net.exe accounts /minpwlen:14 | Out-Null
$lsa = 'HKLM:\SYSTEM\CurrentControlSet\Control\Lsa'
$dg = 'HKLM:\SYSTEM\CurrentControlSet\Control\DeviceGuard'
New-Item $dg -Force -EA SilentlyContinue | Out-Null
# 2 = protected, without a lock in the firmware. With 1, removing
# this value later doesn't undo it.
Set-ItemProperty $lsa RunAsPPL 2 -Type DWord
Set-ItemProperty $lsa LsaCfgFlags 2 -Type DWord
Set-ItemProperty $dg EnableVirtualizationBasedSecurity 1 -Type DWord
Set-ItemProperty $dg RequirePlatformSecurityFeatures 1 -Type DWord
Set-SmbServerConfiguration -RequireSecuritySignature $true -Force
$pol = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows'
# The spooler prints this server's labels; no other computer needs it
$prn = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows NT\Printers'
if (-not (Test-Path $prn)) { New-Item $prn -Force | Out-Null }
Set-ItemProperty $prn RegisterSpoolerRemoteRpcEndPoint 2 -Type DWord
$aud = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies' +
    '\System\Audit'
$sbl = "$pol\PowerShell\ScriptBlockLogging"
$fwd = "$pol\EventLog\EventForwarding\SubscriptionManager"
foreach ($k in $aud, $sbl, $fwd) {
    if (-not (Test-Path $k)) { New-Item $k -Force | Out-Null }
}
Set-ItemProperty $aud ProcessCreationIncludeCmdLine_Enabled 1 `
    -Type DWord
Set-ItemProperty $sbl EnableScriptBlockLogging 1 -Type DWord
Set-ItemProperty $fwd 1 ('Server=http://siem01.corp.corvane.example' +
    ':5985/wsman/SubscriptionManager/WEC,Refresh=60')
Start-Service CorvaneLabel, CorvaneScale
'CHG-0454 applied on app01. Restart to finish.'
