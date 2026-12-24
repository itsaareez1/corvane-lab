package com.corvane.labels;

import java.io.IOException;
import java.io.ObjectInputStream;

/** A barcode. It's drawn by an external program (see ExternalTool),
 *  and the drawing is kept with the element, ready to print. */
public class BarcodeElement extends Element {
    private static final long serialVersionUID = 1L;

    public String symbology;
    public String data;
    public ExternalTool renderer;
    private transient String drawing;

    public BarcodeElement(int x, int y, String symbology, String data,
                          ExternalTool renderer) {
        this.x = x;
        this.y = y;
        this.symbology = symbology;
        this.data = data;
        this.renderer = renderer;
        this.drawing = renderer.run(symbology, data);
    }

    /** The drawing isn't saved in the file, so draw it again when a
     *  layout is loaded. */
    private void readObject(ObjectInputStream in)
            throws IOException, ClassNotFoundException {
        in.defaultReadObject();
        drawing = renderer.run(symbology, data);
    }

    @Override
    public String preview() {
        return "barcode " + symbology + ": " + drawing;
    }
}
