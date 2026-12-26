
# --- Added by the check, after Chapter 5's enable-ssh.ps1 above ---
# Write down what that script left, so that the run can say whether it
# was enough by itself on a machine installed from the disc.
$r = Get-NetFirewallRule -Name OpenSSH-Server-In-TCP -EA SilentlyContinue
$state = @(
    'errors in enable-ssh.ps1: ' + $Error.Count
    'sshd: ' + (Get-Service sshd).Status
    $r | ForEach-Object { 'firewall rule: enabled {0}, profile {1}' -f `
        $_.Enabled, $_.Profile }
    Get-NetConnectionProfile | ForEach-Object { 'network {0}: {1}' -f `
        $_.InterfaceAlias, $_.NetworkCategory }
    'listening on port 22: ' + [bool](Get-NetTCPConnection -LocalPort 22 `
        -State Listen -EA SilentlyContinue)
)
$state | Set-Content C:\first-state.txt
# This virtual machine's network counts as "Public". If the rule that
# Windows brought doesn't cover that, widen it here and say so.
if ($r -and ("$($r.Profile)" -ne 'Any' -or "$($r.Enabled)" -ne 'True')) {
    Set-NetFirewallRule -Name OpenSSH-Server-In-TCP -Profile Any `
        -Enabled True
    'the check widened the firewall rule to every kind of network' |
        Add-Content C:\first-state.txt
}
# Keep the window for a few minutes, so that a picture of the screen
# shows these lines if SSH doesn't answer.
Get-Content C:\first-state.txt
Start-Sleep 300
