package com.corvane.labels;

public class TextElement extends Element {
    private static final long serialVersionUID = 1L;

    public String text;
    public int sizePt;

    public TextElement(int x, int y, String text, int sizePt) {
        this.x = x;
        this.y = y;
        this.text = text;
        this.sizePt = sizePt;
    }

    @Override
    public String preview() {
        return "text " + sizePt + "pt: " + text;
    }
}
