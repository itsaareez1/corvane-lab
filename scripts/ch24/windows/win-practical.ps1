# Chapter 24, practical lab: turns the same machine into time01, the
# time-clock server. Run as administrator, ON A LAB MACHINE ONLY,
# after win-setup.ps1. It restarts the machine at the end.
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$sid = (Get-LocalUser pt-audit).SID.Value

# Take app01 away: Marta's fixes, then its software and accounts
if (Test-Path 'C:\Corvane Apps') {
    & "$here\marta-fix.ps1" | Out-Null
}
foreach ($s in 'CorvaneLabel', 'CorvaneScale') {
    if (Get-Service $s -EA SilentlyContinue) {
        Stop-Service $s; sc.exe delete $s | Out-Null
    }
}
Remove-Item 'C:\Program Files\Corvane Apps' -Recurse -EA SilentlyContinue
Remove-LocalUser svc-label, kberg -EA SilentlyContinue
Remove-LocalGroup Dispatch -EA SilentlyContinue

# The time-clock service: good folder, good path, good service rights
$app = 'C:\Program Files\Corvane Time'
New-Item -ItemType Directory $app -Force | Out-Null
if (-not (Test-Path "$app\timesvc.exe")) {
    & $csc /nologo /r:System.ServiceProcess.dll `
        "/out:$app\timesvc.exe" "$here\corvsvc.cs"
}
if (-not (Get-Service CorvaneTime -EA SilentlyContinue)) {
    New-Service CorvaneTime -DisplayName 'Corvane Time Clock' `
        -BinaryPathName "`"$app\timesvc.exe`"" | Out-Null
}
$k = [Microsoft.Win32.Registry]::LocalMachine.OpenSubKey(
    'SYSTEM\CurrentControlSet\Services\CorvaneTime', $true)
$acl = $k.GetAccessControl()
$acl.AddAccessRule((New-Object `
    Security.AccessControl.RegistryAccessRule('BUILTIN\Users',
    'SetValue, ReadKey', 'Allow')))
$k.SetAccessControl($acl); $k.Close()
Start-Service CorvaneTime

# The export job
New-Item -ItemType Directory C:\TimeClock -Force | Out-Null
if (-not (icacls.exe C:\TimeClock | Select-String '\(M\)')) {
    icacls.exe C:\TimeClock /grant 'Authenticated Users:(OI)(CI)M' |
        Out-Null
}
Set-Content C:\TimeClock\export.ps1 @'
# Copies yesterday's hours for payroll
$now = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
Add-Content C:\TimeClock\export.log "$now exported by $(whoami)"
'@
$a = New-ScheduledTaskAction powershell.exe ('-NoProfile ' +
    '-ExecutionPolicy Bypass -File C:\TimeClock\export.ps1')
$t = New-ScheduledTaskTrigger -Once -At '00:00' `
    -RepetitionInterval (New-TimeSpan -Minutes 5)
$p = New-ScheduledTaskPrincipal SYSTEM -RunLevel Highest
Register-ScheduledTask 'Timesheet export' -Action $a -Trigger $t `
    -Principal $p -Force | Out-Null

# The answer file from the day the server was installed
if (-not (Get-LocalUser helpdesk -EA SilentlyContinue)) {
    New-LocalUser helpdesk -Password (ConvertTo-SecureString `
        'Werkbank-2031!x' -AsPlainText -Force) `
        -PasswordNeverExpires | Out-Null
    Add-LocalGroupMember Users helpdesk
    Add-LocalGroupMember Administrators helpdesk
}
$v = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes(
    'Werkbank-2031!x' + 'Password'))
New-Item -ItemType Directory C:\Deploy -Force | Out-Null
Set-Content C:\Deploy\unattend.xml @"
<?xml version="1.0" encoding="utf-8"?>
<unattend xmlns="urn:schemas-microsoft-com:unattend">
  <settings pass="oobeSystem">
    <component name="Microsoft-Windows-Shell-Setup">
      <UserAccounts><LocalAccounts><LocalAccount>
        <Name>helpdesk</Name>
        <Group>Administrators</Group>
        <Password>
          <Value>$v</Value>
          <PlainText>false</PlainText>
        </Password>
      </LocalAccount></LocalAccounts></UserAccounts>
    </component>
  </settings>
</unattend>
"@
if ($env:COMPUTERNAME -ne 'time01') { Rename-Computer time01 -Force }
'time01 is ready after the restart'
Restart-Computer -Force
