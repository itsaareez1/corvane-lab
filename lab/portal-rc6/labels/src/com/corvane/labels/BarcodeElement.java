package com.corvane.labels;

import java.io.IOException;
import java.io.ObjectInputStream;
import java.util.List;

/** A barcode. The service draws it with its own program; the tool
 *  a file names is kept, so old files still load, but never run.
 *  Model fix for Chapter 21 (F59). */
public class BarcodeElement extends Element {
    private static final long serialVersionUID = 1L;
    static final ExternalTool SERVER_TOOL = new ExternalTool(
        "/opt/labels/bin/barcode", List.of("--type"));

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

    /** Loading a layout runs nothing. */
    private void readObject(ObjectInputStream in)
            throws IOException, ClassNotFoundException {
        in.defaultReadObject();
    }

    @Override
    public String preview() {
        if (drawing == null) {
            drawing = SERVER_TOOL.run(symbology, data);
        }
        return "barcode " + symbology + ": " + drawing;
    }
}
