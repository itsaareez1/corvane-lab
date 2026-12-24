rule gk_look_script
{
    meta:
        description = "The look-around script found on jump01"
        author = "Corvane security team"
        date = "2027-06-04"
        reference = "INC-2027-003"
    strings:
        $banner = "== gk-look ==" ascii
        $name = "gk-look" ascii
        $list = "getent passwd | cut -d: -f1,6" ascii
    condition:
        filesize < 10KB and ($banner or ($name and $list))
}
