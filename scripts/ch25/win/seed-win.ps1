# Chapter 25, Windows lab, step 2: load a domain file into the new
# domain, weaknesses included. LAB ONLY: every password is published.
# Windows sets the dates of passwords and logons itself, so accounts
# are as old as your lab, not as old as the story.
param([string]$File = 'C:\Lab\domain.json')
$ErrorActionPreference = 'Stop'
Import-Module ActiveDirectory, GroupPolicy
$d = Get-Content $File -Raw -Encoding UTF8 | ConvertFrom-Json
$base = (Get-ADDomain).DistinguishedName
$root = "OU=$($d.root),$base"
# Strict password rules come last, or the lab's passwords are refused.
Set-ADDefaultDomainPasswordPolicy $d.domain -MinPasswordLength 7 `
  -ComplexityEnabled $true -LockoutThreshold 0
New-ADOrganizationalUnit $d.root -Path $base `
  -ProtectedFromAccidentalDeletion $false
foreach ($o in $d.ous) {
  New-ADOrganizationalUnit $o -Path $root `
    -ProtectedFromAccidentalDeletion $false
}
foreach ($g in $d.groups) {
  New-ADGroup $g.name -GroupScope Global -Path "OU=Groups,$root" `
    -Description $g.desc
}
$members = @{}
foreach ($u in $d.users) {
  $a = @{
    Name = "$($u.first) $($u.last)"; SamAccountName = $u.sam
    GivenName = $u.first; Surname = $u.last; Department = $u.dept
    Title = $u.title; Description = $u.desc; Enabled = $true
    Path = "OU=$($u.ou),$root"
    UserPrincipalName = "$($u.sam)@$($d.domain)"
    AccountPassword = ConvertTo-SecureString $u.password `
      -AsPlainText -Force
    PasswordNeverExpires = [bool]$u.never_expires
  }
  if (Get-ADObject -Filter "Name -eq '$($a.Name)'" -SearchBase $a.Path) {
    $a.Name += " ($($u.sam))"; $a.DisplayName = $a.Name
  }
  New-ADUser @a
  if ($u.spn) { Set-ADUser $u.sam -ServicePrincipalNames @{Add = $u.spn} }
  if ($u.no_preauth) {
    Set-ADAccountControl $u.sam -DoesNotRequirePreAuth $true
  }
  if ($u.delegate_to) {
    Set-ADUser $u.sam -Add @{'msDS-AllowedToDelegateTo' = $u.delegate_to}
    Set-ADAccountControl $u.sam -TrustedToAuthForDelegation $true
  }
  foreach ($g in $u.groups) { $members[$g] += @($u.sam) }
}
foreach ($g in $members.Keys) { Add-ADGroupMember $g $members[$g] }
foreach ($c in $d.computers) {
  New-ADComputer $c.name -Path "OU=$($c.ou),$root" -Enabled $true `
    -OperatingSystem $c.os -OperatingSystemVersion $c.ver `
    -DNSHostName "$($c.name.ToLower()).$($d.domain)"
  if ($c.unconstrained) {
    Set-ADAccountControl "$($c.name)$" -TrustedForDelegation $true
  }
}
foreach ($g in $d.gpos) {
  $p = New-GPO $g.name
  foreach ($l in $g.link) {
    $to = if ($l -eq 'Domain Controllers') { "OU=$l,$base" }
          else { "OU=$l,$root" }
    New-GPLink -Name $g.name -Target $to | Out-Null
  }
}
if ($d.logon_script) {
  $d.logon_script.lines | Set-Content -Encoding ASCII `
    "C:\Windows\SYSVOL\sysvol\$($d.domain)\scripts\$($d.logon_script.name)"
}
$guid = @{
  WriteMembers  = 'bf9679c0-0de6-11d0-a285-00aa003049e2'
  GetChanges    = '1131f6aa-9c07-11d1-f79f-00c04fc2dcd2'
  GetChangesAll = '1131f6ad-9c07-11d1-f79f-00c04fc2dcd2'
}
foreach ($a in $d.acls) {
  $kind, $name = $a.on -split ':', 2
  if ($kind -eq 'gpo') {
    Set-GPPermission -Name $name -TargetName $a.who -TargetType Group `
      -PermissionLevel GpoEdit | Out-Null
    continue
  }
  $dn = switch ($kind) {
    domain { $base }
    ou     { "OU=$name,$root" }
    group  { (Get-ADGroup $name).DistinguishedName }
  }
  $sid = (Get-ADGroup $a.who).SID
  $none = [guid]::Empty
  $right, $on, $kids = switch ($a.right) {
    GenericAll   { 'GenericAll', $none, 'All' }
    WriteDacl    { 'ReadControl, WriteDacl', $none, 'None' }
    WriteMembers { 'WriteProperty', [guid]$guid.WriteMembers, 'None' }
    default      { 'ExtendedRight', [guid]$guid[$a.right], 'None' }
  }
  $acl = Get-Acl "AD:\$dn"
  $acl.AddAccessRule(
    [DirectoryServices.ActiveDirectoryAccessRule]::new(
      $sid, $right, 'Allow', $on, $kids))
  Set-Acl "AD:\$dn" $acl
}
$p = $d.policy
Set-ADDefaultDomainPasswordPolicy $d.domain `
  -MinPasswordLength $p.min_length -PasswordHistoryCount $p.history `
  -MaxPasswordAge ([timespan]::FromDays($p.max_age)) `
  -MinPasswordAge ([timespan]::FromDays($p.min_age))
"$($d.domain): $($d.users.Count) users, $($d.computers.Count) computers loaded"
# Windows cleans up the permissions of admin groups once an hour. Ask
# for it now, so that a new domain looks like one that has been running.
$root = [ADSI]'LDAP://RootDSE'
$root.Put('runProtectAdminGroupsTask', 1); $root.SetInfo()
