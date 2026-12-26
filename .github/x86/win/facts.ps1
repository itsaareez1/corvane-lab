# What was installed: version, tools, and the permissions on C:\ as
# the installation disc leaves them.
$v = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
'{0}, version {1}, build {2}.{3}, edition {4}' -f $v.ProductName,
    $v.DisplayVersion, $v.CurrentBuild, $v.UBR, $v.EditionID
'Windows PowerShell ' + $PSVersionTable.PSVersion
$s = Get-Service sshd
'sshd: ' + $s.Status + ', ' + $s.StartType
$m = Get-MpComputerStatus
'Defender: product {0}, engine {1}, signatures {2}' -f `
    $m.AMProductVersion, $m.AMEngineVersion, $m.AntivirusSignatureVersion
'--- icacls C:\'
icacls C:\
