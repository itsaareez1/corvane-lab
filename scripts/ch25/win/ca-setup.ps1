# Chapter 25, Windows lab, step 3: certificate services on this server,
# with one template set up the way a supplier's guide asked for.
# LAB ONLY: the template is unsafe on purpose; section 25.11 audits it.
$ErrorActionPreference = 'Stop'
Install-WindowsFeature ADCS-Cert-Authority -IncludeManagementTools |
  Out-Null
$name = (Get-ADDomain).NetBIOSName + ' Issuing CA'
Install-AdcsCertificationAuthority -CAType EnterpriseRootCA -Force `
  -CACommonName $name -KeyLength 3072 -HashAlgorithmName SHA256 `
  -ValidityPeriod Years -ValidityPeriodUnits 5 | Out-Null
$conf = (Get-ADRootDSE).configurationNamingContext
$pks = "CN=Public Key Services,CN=Services,$conf"
$src = Get-ADObject "CN=User,CN=Certificate Templates,$pks" -Properties *
$oidRoot = (Get-ADObject "CN=OID,$pks" `
  -Properties 'msPKI-Cert-Template-OID').'msPKI-Cert-Template-OID'
$n = Get-Random -Minimum 1000000 -Maximum 9999999
$oid = "$oidRoot.$n.$(Get-Random -Minimum 1000000 -Maximum 9999999)"
New-ADObject -Type msPKI-Enterprise-Oid -Path "CN=OID,$pks" `
  -Name "$n.LabRemoteAccess" -OtherAttributes @{
    displayName = 'Remote Access'; flags = 1
    'msPKI-Cert-Template-OID' = $oid }
New-ADObject -Type pKICertificateTemplate -Name RemoteAccess `
  -Path "CN=Certificate Templates,$pks" -OtherAttributes @{
    displayName = 'Remote Access'; revision = 100; flags = 131642
    pKIDefaultKeySpec = 1; pKIMaxIssuingDepth = 0
    pKICriticalExtensions = [string[]]$src.pKICriticalExtensions
    pKIExtendedKeyUsage = [string[]]@('1.3.6.1.5.5.7.3.2')
    'msPKI-Certificate-Application-Policy' =
      [string[]]@('1.3.6.1.5.5.7.3.2')
    pKIKeyUsage = [byte[]]$src.pKIKeyUsage
    pKIExpirationPeriod = [byte[]]$src.pKIExpirationPeriod
    pKIOverlapPeriod = [byte[]]$src.pKIOverlapPeriod
    'msPKI-RA-Signature' = 0; 'msPKI-Enrollment-Flag' = 0
    'msPKI-Private-Key-Flag' = 16; 'msPKI-Certificate-Name-Flag' = 1
    'msPKI-Minimal-Key-Size' = 2048
    'msPKI-Template-Schema-Version' = 2
    'msPKI-Template-Minor-Revision' = 0
    'msPKI-Cert-Template-OID' = $oid }
$dn = "CN=RemoteAccess,CN=Certificate Templates,$pks"
$acl = Get-Acl "AD:\$dn"
$enroll = [guid]'0e10c968-78fb-11d2-90d4-00c04f79dc55'
$acl.AddAccessRule(
  [DirectoryServices.ActiveDirectoryAccessRule]::new(
    (Get-ADGroup 'Domain Users').SID, 'ExtendedRight', 'Allow',
    $enroll, 'None'))
Set-Acl "AD:\$dn" $acl
$ca = Get-ADObject -SearchBase "CN=Enrollment Services,$pks" `
  -Filter "objectClass -eq 'pKIEnrollmentService'"
Set-ADObject $ca -Add @{certificateTemplates = 'RemoteAccess'}
Restart-Service certsvc
"$name is ready"
