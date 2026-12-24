// A do-nothing Windows service for the Chapter 24 lab. It starts,
// waits and stops. It's built twice: labelsvc.exe and scalesvc.exe.
using System.ServiceProcess;
public class CorvSvc : ServiceBase {
    protected override void OnStart(string[] args) { }
    protected override void OnStop() { }
    public static void Main() { ServiceBase.Run(new CorvSvc()); }
}
