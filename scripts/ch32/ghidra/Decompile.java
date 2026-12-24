// Print functions as C. Arguments: addresses or names.
import java.io.PrintWriter;
import ghidra.app.decompiler.*;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;

public class Decompile extends GhidraScript {
    public void run() throws Exception {
        DecompInterface d = new DecompInterface();
        DecompileOptions o = new DecompileOptions();
        o.setMaxWidth(68);
        d.setOptions(o);
        d.openProgram(currentProgram);
        try (PrintWriter out = new PrintWriter("/tmp/ghidra.out")) {
            for (String s : getScriptArgs()) {
                Function f = null;
                for (Function g : currentProgram.getFunctionManager()
                        .getFunctions(true))
                    if (g.getName().equals(s))
                        f = g;
                if (f == null && toAddr(s) != null)
                    f = getFunctionContaining(toAddr(s));
                if (f == null) {
                    out.println("no function " + s);
                    continue;
                }
                DecompileResults r = d.decompileFunction(f, 60, monitor);
                out.println(r.decompileCompleted()
                    ? r.getDecompiledFunction().getC().strip()
                    : r.getErrorMessage());
            }
        }
    }
}
