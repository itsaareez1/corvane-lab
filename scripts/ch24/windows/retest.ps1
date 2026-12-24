# Chapter 24: tries F92 to F95 again from an ordinary account.
# It logs in first; if the login fails, you see nothing at all,
# which is not the same as "fixed".
$ErrorActionPreference = 'SilentlyContinue'
"testing as $(whoami)"
function Show($Id, $Open, $Text) {
    "$Id  $(if ($Open) { 'OPEN ' } else { 'FIXED' })  $Text"
}
$svc = 'HKLM:\SYSTEM\CurrentControlSet\Services'
$bad = $false
foreach ($s in 'CorvaneLabel', 'CorvaneScale') {
    $p = (Get-ItemProperty "$svc\$s").ImagePath
    if ($p -notmatch '^"') { $bad = $true }
    $d = Split-Path ($p -replace '"')
    while ($d -and $d -ne 'C:\') {
        $f = Join-Path $d 'pt-write-test.tmp'
        [IO.File]::WriteAllText($f, 'test')
        if (Test-Path $f) { $bad = $true; Remove-Item $f }
        $d = Split-Path $d
    }
}
Show 'F92' $bad 'service folders and unquoted paths'
# Asks for a change that changes nothing: the start type it has now
$r = sc.exe config CorvaneScale start= auto
Show 'F93' ("$r" -match 'SUCCESS') 'change the scale service'
$k = 'SOFTWARE\Policies\Microsoft\Windows\Installer'
$m = (Get-ItemProperty "HKLM:\$k").AlwaysInstallElevated
$u = (Get-ItemProperty "HKCU:\$k").AlwaysInstallElevated
Show 'F94' ($m -eq 1 -or $u -eq 1) 'install as SYSTEM'
$w = Get-ItemProperty ('HKLM:\SOFTWARE\Microsoft\Windows NT\' +
    'CurrentVersion\Winlogon')
Add-Type -AssemblyName System.DirectoryServices.AccountManagement
$c = New-Object DirectoryServices.AccountManagement.PrincipalContext(
    'Machine')
$old = $c.ValidateCredentials('svc-label', 'Etikett-0611!')
Show 'F95' ($w.DefaultPassword -or $old) `
    'autologon password readable, or the old one still valid'
