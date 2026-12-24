// Give functions the names that you've worked out: ADDRESS=NAME ...
import ghidra.app.script.GhidraScript;
import ghidra.program.model.symbol.SourceType;

public class Names extends GhidraScript {
    public void run() throws Exception {
        for (String s : getScriptArgs()) {
            String[] x = s.split("=");
            getFunctionAt(toAddr(x[0])).setName(x[1],
                SourceType.USER_DEFINED);
        }
    }
}
