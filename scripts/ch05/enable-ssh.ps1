# Chapter 5: turn on key-only SSH on a Windows Server lab machine.
# These are the steps the book's test runs used on 18 December 2026,
# sent through the cloud provider's "run command" feature. Replace
# the key with the contents of YOUR public key file (one line).
$k = "ssh-ed25519 AAAA...your-public-key... corvane-win-lab"
if (-not (Get-Service sshd -EA SilentlyContinue)) {
    Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0 |
        Out-Null
}
Set-Service sshd -StartupType Automatic
Start-Service sshd
# Administrators' keys go in one shared file, readable only by
# Administrators and SYSTEM, or sshd ignores it.
$f = "C:\ProgramData\ssh\administrators_authorized_keys"
Set-Content $f $k -Encoding ascii
icacls $f /inheritance:r /grant "Administrators:F" `
    /grant "SYSTEM:F" | Out-Null
# Keys only: no passwords, no keyboard-interactive prompts. The second
# line goes at the TOP of the file: its last lines are a block that
# applies to administrators only.
$c = "C:\ProgramData\ssh\sshd_config"
$t = (Get-Content $c) -replace "^#?PasswordAuthentication .*",
    "PasswordAuthentication no"
Set-Content $c (@("KbdInteractiveAuthentication no") + $t) `
    -Encoding ascii
# Log in to Windows PowerShell rather than cmd.exe.
New-ItemProperty HKLM:\SOFTWARE\OpenSSH -Name DefaultShell `
    -Value C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe `
    -PropertyType String -Force | Out-Null
if (-not (Get-NetFirewallRule -Name OpenSSH-Server-In-TCP `
        -EA SilentlyContinue)) {
    New-NetFirewallRule -Name OpenSSH-Server-In-TCP `
        -DisplayName "OpenSSH Server (sshd)" -Enabled True `
        -Direction Inbound -Protocol TCP -Action Allow -LocalPort 22 |
        Out-Null
}
Restart-Service sshd
# On a server installed from Microsoft's disc, Windows brings this
# firewall rule itself, for networks it calls Private only, and a new
# virtual machine's network counts as Public. If SSH doesn't answer
# from another computer, widen the rule (on a lab machine only):
#   Set-NetFirewallRule -Name OpenSSH-Server-In-TCP -Profile Any
