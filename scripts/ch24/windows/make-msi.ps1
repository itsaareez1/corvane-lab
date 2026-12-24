# Chapter 24: builds pt-proof.msi, a Windows Installer package that
# installs nothing. Its one action writes the output of whoami to
# C:\Corvane Apps\pt-proof.txt. Run it on your own Windows machine.
$ErrorActionPreference = 'Stop'
[string]$msi = "$(Get-Location)\pt-proof.msi"
Remove-Item $msi -EA SilentlyContinue
$inst = New-Object -ComObject WindowsInstaller.Installer
function Call($o, $m, $a) {
    $o.GetType().InvokeMember($m, 'InvokeMethod', $null, $o, $a)
}
function Set-Prop($o, $m, $a) {
    [void]$o.GetType().InvokeMember($m, 'SetProperty', $null, $o, $a)
}
$db = Call $inst 'OpenDatabase' @($msi, 3)
function Sql($q) {
    $v = Call $db 'OpenView' @($q)
    [void](Call $v 'Execute' $null); [void](Call $v 'Close' $null)
}
Sql ('CREATE TABLE `Property` (`Property` CHAR(72) NOT NULL, ' +
    '`Value` CHAR(0) NOT NULL PRIMARY KEY `Property`)')
Sql ('CREATE TABLE `Directory` (`Directory` CHAR(72) NOT NULL, ' +
    '`Directory_Parent` CHAR(72), `DefaultDir` CHAR(255) NOT NULL ' +
    'PRIMARY KEY `Directory`)')
Sql ('CREATE TABLE `Feature` (`Feature` CHAR(38) NOT NULL, ' +
    '`Feature_Parent` CHAR(38), `Title` CHAR(64), ' +
    '`Description` CHAR(255), `Display` SHORT, `Level` SHORT ' +
    'NOT NULL, `Directory_` CHAR(72), `Attributes` SHORT NOT NULL ' +
    'PRIMARY KEY `Feature`)')
Sql ('CREATE TABLE `Component` (`Component` CHAR(72) NOT NULL, ' +
    '`ComponentId` CHAR(38), `Directory_` CHAR(72) NOT NULL, ' +
    '`Attributes` SHORT NOT NULL, `Condition` CHAR(255), ' +
    '`KeyPath` CHAR(72) PRIMARY KEY `Component`)')
Sql ('CREATE TABLE `FeatureComponents` (`Feature_` CHAR(38) ' +
    'NOT NULL, `Component_` CHAR(72) NOT NULL ' +
    'PRIMARY KEY `Feature_`, `Component_`)')
Sql ('CREATE TABLE `CustomAction` (`Action` CHAR(72) NOT NULL, ' +
    '`Type` SHORT NOT NULL, `Source` CHAR(72), `Target` CHAR(255) ' +
    'PRIMARY KEY `Action`)')
Sql ('CREATE TABLE `InstallExecuteSequence` (`Action` CHAR(72) ' +
    'NOT NULL, `Condition` CHAR(255), `Sequence` SHORT ' +
    'PRIMARY KEY `Action`)')
$code = '{' + [guid]::NewGuid().ToString().ToUpper() + '}'
foreach ($p in @('ProductName', 'PT proof'), @('ProductCode', $code),
    @('ProductVersion', '1.0.0'), @('ProductLanguage', '1033'),
    @('Manufacturer', 'Penetration test'), @('ALLUSERS', '1')) {
    Sql ("INSERT INTO ``Property`` (``Property``, ``Value``) " +
        "VALUES ('$($p[0])', '$($p[1])')")
}
Sql ("INSERT INTO ``Directory`` (``Directory``, ``DefaultDir``) " +
    "VALUES ('TARGETDIR', 'SourceDir')")
Sql ("INSERT INTO ``Feature`` (``Feature``, ``Level``, " +
    "``Attributes``) VALUES ('Main', 1, 0)")
# An empty component, because a feature without one isn't installed
$comp = '{' + [guid]::NewGuid().ToString().ToUpper() + '}'
Sql ("INSERT INTO ``Component`` (``Component``, ``ComponentId``, " +
    "``Directory_``, ``Attributes``) VALUES ('Empty', '$comp', " +
    "'TARGETDIR', 256)")
Sql ("INSERT INTO ``FeatureComponents`` (``Feature_``, " +
    "``Component_``) VALUES ('Main', 'Empty')")
# 3106 = run a command, during the installation, as the installer
Sql ("INSERT INTO ``CustomAction`` (``Action``, ``Type``, " +
    "``Source``, ``Target``) VALUES ('Proof', 3106, 'TARGETDIR', " +
    "'cmd.exe /c whoami > `"C:\Corvane Apps\pt-proof.txt`"')")
foreach ($s in @('CostInitialize', 800), @('FileCost', 900),
    @('CostFinalize', 1000), @('InstallValidate', 1400),
    @('InstallInitialize', 1500), @('Proof', 2000),
    @('InstallFinalize', 6600)) {
    Sql ("INSERT INTO ``InstallExecuteSequence`` (``Action``, " +
        "``Sequence``) VALUES ('$($s[0])', $($s[1]))")
}
$si = $db.GetType().InvokeMember('SummaryInformation', 'GetProperty',
    $null, $db, @(10))
$rev = '{' + [guid]::NewGuid().ToString().ToUpper() + '}'
foreach ($p in @(2, 'PT proof'), @(7, 'x64;1033'), @(9, $rev),
    @(14, 200), @(15, 2)) { Set-Prop $si 'Property' $p }
[void](Call $si 'Persist' $null)
[void](Call $db 'Commit' $null)
"built $msi"
