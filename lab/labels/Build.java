import javax.tools.ToolProvider;
import java.nio.file.*;
import java.util.*;

/** Build.java SRC OUT: compiles every .java file under SRC into OUT,
 *  with the compiler in the Java runtime (there's no javac). */
public class Build {
    public static void main(String[] a) throws Exception {
        List<String> args = new ArrayList<>(List.of("-d", a[1]));
        try (var files = Files.walk(Path.of(a[0]))) {
            files.filter(p -> p.toString().endsWith(".java"))
                 .forEach(p -> args.add(p.toString()));
        }
        int rc = ToolProvider.getSystemJavaCompiler().run(
            null, null, null, args.toArray(String[]::new));
        System.exit(rc);
    }
}
