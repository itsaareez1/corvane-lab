# Chapter 25: which published certificate templates could let somebody
# get a certificate in another person's name? Reads the directory only;
# an ordinary domain account can run it.
$conf = ([ADSI]'LDAP://RootDSE').configurationNamingContext
$pks = "CN=Public Key Services,CN=Services,$conf"
$logon = @{ '1.3.6.1.5.5.7.3.2' = 'Client Authentication'
  '1.3.6.1.4.1.311.20.2.2' = 'Smart Card Logon'
  '1.3.6.1.5.2.3.4' = 'PKINIT'; '2.5.29.37.0' = 'Any Purpose' }
$enroll = '0e10c968-78fb-11d2-90d4-00c04f79dc55',
  '00000000-0000-0000-0000-000000000000'
# Everyone, Authenticated Users, Domain Users, Domain Computers
$broad = '^(S-1-1-0|S-1-5-11|S-1-5-21-.*-(513|515))$'
$cas = ([ADSI]"LDAP://CN=Enrollment Services,$pks").Children
foreach ($ca in $cas) {
  "CA: $($ca.cn) on $($ca.dNSHostName)"
  foreach ($t in $ca.certificateTemplates | Sort-Object) {
    $o = [ADSI]"LDAP://CN=$t,CN=Certificate Templates,$pks"
    $eku = @($o.pKIExtendedKeyUsage)
    $who = foreach ($r in $o.ObjectSecurity.GetAccessRules($true, $true,
        [Security.Principal.SecurityIdentifier])) {
      $all = $r.ActiveDirectoryRights -match 'GenericAll'
      $ext = $r.ActiveDirectoryRights -match 'ExtendedRight' -and
        "$($r.ObjectType)" -in $enroll
      if ($r.AccessControlType -eq 'Allow' -and ($all -or $ext) -and
          "$($r.IdentityReference)" -match $broad) {
        $r.IdentityReference.Translate(
          [Security.Principal.NTAccount]).Value
      }
    }
    $q = [ordered]@{
      'requester names the subject' =
        ([int]"$($o.'msPKI-Certificate-Name-Flag')" -band 1) -ne 0
      'good for logging on' = -not $eku.Count -or
        @($eku | Where-Object { $logon[$_] }).Count -gt 0
      'every user or PC may enroll' = @($who).Count -gt 0
      'nobody approves' =
        ([int]"$($o.'msPKI-Enrollment-Flag')" -band 2) -eq 0 -and
        [int]"$($o.'msPKI-RA-Signature')" -eq 0
    }
    $yes = @($q.Keys | Where-Object { $q[$_] })
    $word = if ($yes.Count -eq 4) { 'FAIL' } else { 'ok  ' }
    "$word $t"
    if ($yes.Count -eq 4) { $yes | ForEach-Object { "       $_" } }
  }
}
