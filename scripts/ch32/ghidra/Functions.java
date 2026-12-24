// List the functions of a program: address, bytes, callers, name.
import java.io.PrintWriter;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;

public class Functions extends GhidraScript {
    public void run() throws Exception {
        try (PrintWriter out = new PrintWriter("/tmp/ghidra.out")) {
            for (Function f : currentProgram.getFunctionManager()
                    .getFunctions(true)) {
                if (f.isThunk())
                    continue;
                out.printf("%s %5d bytes %2d callers  %s%n",
                    f.getEntryPoint(), f.getBody().getNumAddresses(),
                    f.getCallingFunctions(monitor).size(), f.getName());
            }
        }
    }
}
