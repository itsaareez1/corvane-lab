# Chapter 24: what an ordinary account can learn about a Windows
# server. Read-only: it writes nothing and installs nothing.
# It reads the registry instead of asking the service manager,
# because that refuses to list services for a network logon.
$ErrorActionPreference = 'SilentlyContinue'
$me = [Security.Principal.WindowsIdentity]::GetCurrent()
$mine = @($me.User.Value) + $me.Groups.Value
$hklm = 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
$svc = 'HKLM:\SYSTEM\CurrentControlSet\Services'

# Can this token write here? Files 2, append 4, delete 0x10000,
# change permissions 0x40000, take ownership 0x80000, generic
# write and generic all.
function Can-Write($Path) {
    # Not -LiteralPath: it fails on registry keys, without a result
    $acl = Get-Acl -Path ([WildcardPattern]::Escape($Path))
    if (-not $acl) { $script:unread++; return }
    $script:checked++
    $rules = $acl.GetAccessRules($true, $true,
        [Security.Principal.SecurityIdentifier])
    foreach ($r in $rules) {
        if ($r.AccessControlType -ne 'Allow') { continue }
        if ($r.PropagationFlags -band 2) { continue }   # children only
        if ($r.IdentityReference.Value -notin $mine) { continue }
        $m = if ($r -is [Security.AccessControl.RegistryAccessRule]) {
            [int]$r.RegistryRights -band 0x500D0006
        } else { [int]$r.FileSystemRights -band 0x500D0006 }
        if ($m) { return $true }
    }
    $false
}
function Exe-Of($Cmd) {
    if ($Cmd -match '^\s*"([^"]+)"') { return $Matches[1] }
    if ($Cmd -match '^(.*?\.(exe|sys|bat|cmd))') { return $Matches[1] }
}

'== host'
$v = Get-ItemProperty $hklm
"$env:COMPUTERNAME  $($v.ProductName)"
"build $($v.CurrentBuild).$($v.UBR)  version $($v.DisplayVersion)"
''
'== who I am'
$me.Name
($me.Groups | ForEach-Object {
    $_.Translate([Security.Principal.NTAccount]).Value }) -join ', '
''
'== local groups'
foreach ($g in Get-LocalGroup) {
    $m = Get-LocalGroupMember $g.Name |
        ForEach-Object { $_.Name -replace '^.*\\' }
    if ($m) { "$($g.Name): $($m -join ', ')" }
}
''
'== services whose program is outside Windows and Program Files'
foreach ($k in Get-ChildItem $svc) {
    $p = Get-ItemProperty $k.PSPath
    if (-not $p.ImagePath -or $p.Type -lt 16) { continue }
    $exe = [Environment]::ExpandEnvironmentVariables($p.ImagePath)
    if ($exe -match ('^"?(C:\\Windows|\\SystemRoot|System32|' +
        'C:\\Program Files|C:\\ProgramData\\Microsoft)')) { continue }
    "$($k.PSChildName): $($p.ObjectName)"
    "    $($p.ImagePath)"
}
''
'== unquoted service paths with a space'
foreach ($k in Get-ChildItem $svc) {
    $p = (Get-ItemProperty $k.PSPath).ImagePath
    if ($p -match '^[^"]* [^"]*\.exe' -and
        $p -notmatch '^\S+\.(exe|sys)') { "$($k.PSChildName): $p" }
}
''
'== service programs, folders and keys I can write to'
# Every user can add files to C:\ProgramData; that's normal
$skip = 'C:\', 'C:\ProgramData'
$checked = 0; $unread = 0
$found = foreach ($k in Get-ChildItem $svc) {
    if (Can-Write $k.PSPath) { "key: $($k.PSChildName)" }
    $exe = Exe-Of ([Environment]::ExpandEnvironmentVariables(
        (Get-ItemProperty $k.PSPath).ImagePath))
    if (-not $exe -or -not (Test-Path -LiteralPath $exe)) { continue }
    if (Can-Write $exe) { "program: $exe" }
    $d = Split-Path $exe
    while ($d) {
        if ($d -notin $skip -and (Can-Write $d)) { "folder: $d" }
        $d = Split-Path $d
    }
}
$found | Select-Object -Unique
"(checked $checked, couldn't read $unread)"
''
'== folders in the system PATH I can write to'
$path = (Get-ItemProperty ('HKLM:\SYSTEM\CurrentControlSet\Control' +
    '\Session Manager\Environment')).Path
foreach ($d in $path -split ';') {
    if ($d -and (Can-Write $d)) { $d }
}
''
'== folders in C:\ that Windows did not make'
$own = 'PerfLogs', 'Program Files', 'Program Files (x86)', 'Users',
    'Windows'
Get-ChildItem C:\ -Directory | Where-Object Name -notin $own |
    ForEach-Object { $_.FullName }
''
'== scheduled tasks outside \Microsoft\'
Get-ScheduledTask | Where-Object TaskPath -notlike '\Microsoft\*' |
    ForEach-Object {
        "$($_.TaskName): $($_.Principal.UserId)"
        foreach ($a in $_.Actions) {
            "    $($a.Execute) $($a.Arguments)" }
    }
''
'== starts at every logon'
foreach ($k in 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run',
    ('HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\' +
     'CurrentVersion\Run')) {
    $r = Get-Item $k
    foreach ($n in $r.Property) { "${n}: $($r.GetValue($n))" }
}
''
'== AlwaysInstallElevated (both must be 1)'
foreach ($h in 'HKLM', 'HKCU') {
    $x = (Get-ItemProperty ("${h}:\SOFTWARE\Policies\Microsoft\" +
        'Windows\Installer')).AlwaysInstallElevated
    "${h}: $(if ($null -eq $x) { 'not set' } else { $x })"
}
''
'== places passwords are left'
$w = Get-ItemProperty "$hklm\Winlogon"
if ($w.DefaultPassword) {
    "autologon: $($w.DefaultUserName), password in the registry"
}
foreach ($f in 'C:\Windows\Panther\unattend.xml',
    'C:\Windows\Panther\Unattend\unattend.xml',
    'C:\Windows\System32\Sysprep\unattend.xml',
    'C:\unattend.xml', 'C:\Deploy\unattend.xml') {
    if (Test-Path $f) {
        $t = Get-Content $f -Raw
        if ($t) { "readable: $f" } else { "not readable: $f" }
    }
}
Get-ChildItem ('C:\Users\*\AppData\Roaming\Microsoft\Windows\' +
    'PowerShell\PSReadLine\*.txt') |
    ForEach-Object { "history: $($_.FullName)" }
