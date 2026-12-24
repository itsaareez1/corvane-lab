# Chapter 5 transcript runner (runs on the lab VM).
# Reads one PowerShell command per line, prints a prompt line,
# runs the command and prints its output and success flag.
param([string]$File)
$ErrorActionPreference = 'Continue'
Set-Location $HOME
foreach ($line in Get-Content $File) {
  if ($line -match '^\s*$' -or $line -match '^#') { continue }
  "### PS $((Get-Location).Path)> $line"
  $global:LASTEXITCODE = 0
  try {
    $out = Invoke-Expression $line 2>&1 | Out-String -Width 110
    $ok = $?
  } catch { $out = $_ | Out-String -Width 110; $ok = $false }
  $out.TrimEnd()
  "(ok=$ok exit=$LASTEXITCODE)"
  ""
}
