package com.corvane.labels;

import java.io.Serializable;

/** Something printed on a label, at a position in millimetres. */
public abstract class Element implements Serializable {
    private static final long serialVersionUID = 1L;

    public int x;
    public int y;

    /** One line for the preview. */
    public abstract String preview();
}
