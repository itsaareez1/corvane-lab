package com.corvane.labels;

import java.io.Serializable;
import java.util.ArrayList;
import java.util.List;

/** A label design: its size and what's on it. The Label Designer
 *  (the desktop app customers download) saves one as a .cvl file,
 *  which is this object, serialized. */
public class LabelLayout implements Serializable {
    private static final long serialVersionUID = 1L;

    public String name;
    public int widthMm;
    public int heightMm;
    public List<Element> elements = new ArrayList<>();

    public LabelLayout(String name, int widthMm, int heightMm) {
        this.name = name;
        this.widthMm = widthMm;
        this.heightMm = heightMm;
    }
}
