package com.corvane.labels;

import java.io.Serializable;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.TimeUnit;

/** A program that draws something, with its options. The Designer
 *  saves which tool drew each barcode, so a label prints the same
 *  everywhere. */
public class ExternalTool implements Serializable {
    private static final long serialVersionUID = 1L;

    public String program;
    public List<String> options = new ArrayList<>();

    public ExternalTool(String program, List<String> options) {
        this.program = program;
        this.options = options;
    }

    /** Runs the program with its options and the arguments, and
     *  returns what it prints (at most 10 seconds). */
    public String run(String... args) {
        List<String> cmd = new ArrayList<>();
        cmd.add(program);
        cmd.addAll(options);
        cmd.addAll(List.of(args));
        try {
            Process p = new ProcessBuilder(cmd).redirectErrorStream(true)
                                               .start();
            if (!p.waitFor(10, TimeUnit.SECONDS)) {
                p.destroyForcibly();
                return "(timed out)";
            }
            return new String(p.getInputStream().readAllBytes(),
                              StandardCharsets.UTF_8).strip();
        } catch (Exception e) {
            return "(" + e.getMessage() + ")";
        }
    }
}
