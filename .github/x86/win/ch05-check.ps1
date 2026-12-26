# After stage-incident.txt: did Windows write the events that the
# chapter's investigation starts from?
$since = (Get-Date).AddHours(-2)
$want = @{ 4720 = 'Security'; 4732 = 'Security'; 7045 = 'System' }
foreach ($id in ($want.Keys | Sort-Object)) {
    $n = @(Get-WinEvent -FilterHashtable @{ LogName = $want[$id]
        Id = $id; StartTime = $since } -EA SilentlyContinue).Count
    'event {0} in {1}: {2}' -f $id, $want[$id], $n
}
