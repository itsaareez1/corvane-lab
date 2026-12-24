// Tell Ghidra that a function begins at an address.
import ghidra.app.script.GhidraScript;

public class Create extends GhidraScript {
    public void run() throws Exception {
        for (String s : getScriptArgs())
            createFunction(toAddr(s), null);
    }
}
