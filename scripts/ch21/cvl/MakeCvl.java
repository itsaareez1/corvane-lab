import com.corvane.labels.*;
import java.io.ObjectOutputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;

/** MakeCvl.java: writes a label layout file (.cvl) to standard
 *  output, as the Label Designer saves one. The classes it uses are
 *  the Designer's own, in com/corvane/labels.
 *    java MakeCvl.java label              a normal 100x150 label
 *    java MakeCvl.java map                a HashMap, not a layout
 *    java MakeCvl.java tool PROGRAM ARG.. a barcode drawn by PROGRAM
 *  LAB ONLY. */
public class MakeCvl {
    static final ExternalTool BARCODE = new ExternalTool(
        "/opt/labels/bin/barcode", List.of("--type"));

    public static void main(String[] a) throws Exception {
        Object out;
        if (a[0].equals("map")) {
            HashMap<String, String> map = new HashMap<>();
            map.put("name", "not a label");
            out = map;
        } else {
            LabelLayout l = new LabelLayout("Pallet label", 100, 150);
            l.elements.add(new TextElement(5, 5, "Pentest Company B", 14));
            // Made with a harmless tool, so nothing runs here: the
            // constructor draws the barcode at once.
            BarcodeElement b = new BarcodeElement(5, 40, "code128",
                "CVN-2703", new ExternalTool("/bin/true", List.of()));
            b.renderer = BARCODE;
            if (a[0].equals("tool")) {
                b.renderer = new ExternalTool(a[1],
                    new ArrayList<>(List.of(a).subList(2, a.length)));
            }
            l.elements.add(b);
            out = l;
        }
        try (ObjectOutputStream o = new ObjectOutputStream(System.out)) {
            o.writeObject(out);
        }
    }
}
