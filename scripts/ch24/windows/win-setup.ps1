# Chapter 24: turn a lab Windows Server into app01, Corvane's label
# server, with its misconfigurations. Run as administrator, ON A LAB
# MACHINE ONLY: every password here is published in the book.
# usage: win-setup.ps1 -Key "ssh-ed25519 AAAA... your-public-key"
param([string]$Key)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"

# --- Undo marta-fix.ps1, if it has run ----------------------------
$old = 'C:\Program Files\Corvane Apps'
if (Test-Path $old) {
    foreach ($s in 'CorvaneLabel', 'CorvaneScale') {
        if (Get-Service $s -EA SilentlyContinue) {
            Stop-Service $s; sc.exe delete $s | Out-Null
        }
    }
    Start-Sleep 2
    Remove-Item $old -Recurse -Force
    net.exe accounts /minpwlen:0 | Out-Null
    $c = 'HKLM:\SYSTEM\CurrentControlSet\Control'
    foreach ($v in 'RunAsPPL', 'LsaCfgFlags') {
        Remove-ItemProperty "$c\Lsa" $v -EA SilentlyContinue
    }
    foreach ($v in 'EnableVirtualizationBasedSecurity',
        'RequirePlatformSecurityFeatures') {
        Remove-ItemProperty "$c\DeviceGuard" $v -EA SilentlyContinue
    }
    Set-SmbServerConfiguration -RequireSecuritySignature $false -Force
    $p = 'HKLM:\SOFTWARE\Policies\Microsoft'
    foreach ($k in "$p\Windows NT\Printers",
        "$p\Windows\PowerShell", "$p\Windows\EventLog",
        ('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\' +
         'Policies\System\Audit')) {
        Remove-Item $k -Recurse -EA SilentlyContinue
    }
    if (Get-LocalUser svc-label -EA SilentlyContinue) {
        Set-LocalUser svc-label -Password (ConvertTo-SecureString `
            'Etikett-0611!' -AsPlainText -Force)
    }
    'put back; restart to finish'
}

# --- People and groups -------------------------------------------
function Add-Person($Name, $Full, $Pass, $Groups) {
    if (-not (Get-LocalUser $Name -EA SilentlyContinue)) {
        $s = ConvertTo-SecureString $Pass -AsPlainText -Force
        New-LocalUser $Name -FullName $Full -Password $s `
            -PasswordNeverExpires | Out-Null
    }
    foreach ($g in $Groups) {
        Add-LocalGroupMember $g $Name -EA SilentlyContinue
    }
}
if (-not (Get-LocalGroup Dispatch -EA SilentlyContinue)) {
    New-LocalGroup Dispatch -Description 'Prints labels' | Out-Null
}
Add-Person mlindqvist 'Marta Lindqvist' 'Lab-River-2027!' `
    Users, Administrators
Add-Person svc-label 'Label station' 'Etikett-0611!' `
    Users, Administrators
Add-Person kberg 'Kristin Berg' 'Lab-Stone-2027!' Users, Dispatch
Add-Person pt-audit 'Penetration test, until 30 April' `
    'Lab-Maple-2027!' Users, Dispatch, 'OpenSSH Users',
    'Remote Desktop Users'

# --- pt-audit logs in with your SSH key ---------------------------
if ($Key) {
    Add-Type -Namespace Win32 -Name Profile -MemberDefinition @'
[DllImport("userenv.dll", CharSet = CharSet.Unicode)]
public static extern int CreateProfile(string sid, string name,
    System.Text.StringBuilder path, uint len);
'@
    $sid = (Get-LocalUser pt-audit).SID.Value
    $path = New-Object System.Text.StringBuilder 260
    [void][Win32.Profile]::CreateProfile($sid, 'pt-audit', $path, 260)
    $ssh = 'C:\Users\pt-audit\.ssh'
    New-Item -ItemType Directory $ssh -Force | Out-Null
    Set-Content "$ssh\authorized_keys" $Key -Encoding ascii
}

# --- The label software, as its supplier installed it -------------
$app = 'C:\Corvane Apps\Label Station'
New-Item -ItemType Directory $app -Force | Out-Null
foreach ($n in 'labelsvc', 'scalesvc') {
    if (-not (Test-Path "$app\$n.exe")) {
        & $csc /nologo /r:System.ServiceProcess.dll `
            "/out:$app\$n.exe" "$here\corvsvc.cs"
    }
}
if (-not (Get-Service CorvaneLabel -EA SilentlyContinue)) {
    New-Service CorvaneLabel -DisplayName 'Corvane Label Service' `
        -BinaryPathName "$app\labelsvc.exe" | Out-Null
    New-Service CorvaneScale -DisplayName 'Corvane Pallet Scale' `
        -BinaryPathName "`"$app\scalesvc.exe`"" | Out-Null
}
# Dispatch may query, start and stop the label service...
$g = (Get-LocalGroup Dispatch).SID.Value
$base = 'D:(A;;CCLCSWRPWPDTLOCRRC;;;SY)' +
    '(A;;CCDCLCSWRPWPDTLOCRSDRCWDWO;;;BA)' +
    '(A;;CCLCSWLOCRRC;;;IU)(A;;CCLCSWLOCRRC;;;SU)'
sc.exe sdset CorvaneLabel "$base(A;;CCLCSWRPWPLOCRRC;;;$g)" |
    Out-Null
# ...and, on the scale service, one thing more.
sc.exe sdset CorvaneScale "$base(A;;CCDCLCSWRPWPLOCRRC;;;$g)" |
    Out-Null
Start-Service CorvaneLabel, CorvaneScale

# --- The supplier's three requests --------------------------------
# 1. Updates that install without an administrator
$inst = 'SOFTWARE\Policies\Microsoft\Windows\Installer'
New-Item "HKLM:\$inst" -Force | Out-Null
Set-ItemProperty "HKLM:\$inst" AlwaysInstallElevated 1 -Type DWord
if (Test-Path C:\Users\pt-audit\NTUSER.DAT) {
    $sid = (Get-LocalUser pt-audit).SID.Value
    $hive = "HKU\$sid"
    $loaded = Test-Path "Registry::$hive"
    if (-not $loaded) {
        $hive = 'HKU\pt'
        reg.exe load $hive C:\Users\pt-audit\NTUSER.DAT | Out-Null
    }
    reg.exe add "$hive\$inst" /v AlwaysInstallElevated /t REG_DWORD `
        /d 1 /f | Out-Null
    if (-not $loaded) {
        [gc]::Collect(); Start-Sleep 1
        reg.exe unload $hive | Out-Null
    }
}
# 2. The label screen comes back by itself after a restart
$wl = 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon'
Set-ItemProperty $wl AutoAdminLogon '1'
Set-ItemProperty $wl DefaultUserName 'svc-label'
Set-ItemProperty $wl DefaultDomainName $env:COMPUTERNAME
Set-ItemProperty $wl DefaultPassword 'Etikett-0611!'
# 3. No virus scanning of the program folder
Add-MpPreference -ExclusionPath 'C:\Corvane Apps'

# --- The test files, where every desktop user can read them -------
$pub = 'C:\Users\Public\ch24'
New-Item -ItemType Directory $pub -Force | Out-Null
& $csc /nologo "/out:$here\proof.exe" "$here\proof.cs"
Push-Location $pub
& "$here\make-msi.ps1" | Out-Null
Pop-Location
Copy-Item "$here\uac-test.ps1" $pub

'app01 is ready'
