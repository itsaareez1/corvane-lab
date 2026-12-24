// Chapter 24's proof program: writes who it ran as, and when, to
// pt-proof.txt in its own folder. It does nothing else.
using System;
using System.IO;
using System.Security.Principal;
public class Proof {
    public static void Main() {
        string dir = AppDomain.CurrentDomain.BaseDirectory;
        File.WriteAllText(Path.Combine(dir, "pt-proof.txt"),
            WindowsIdentity.GetCurrent().Name + " "
            + DateTime.Now.ToString("HH:mm:ss") + "\r\n");
    }
}
