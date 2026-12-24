package example.corvane.driver;

import android.app.Activity;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

/** Small helpers for the screens. */
class Ui {
    static LinearLayout page(Activity a) {
        LinearLayout l = new LinearLayout(a);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(48, 40, 48, 40);
        return l;
    }

    static EditText field(Activity a, String hint, int type) {
        EditText e = new EditText(a);
        e.setHint(hint);
        e.setInputType(type);
        return e;
    }

    static TextView text(Activity a, String s, int size) {
        TextView t = new TextView(a);
        t.setText(s);
        t.setTextSize(size);
        t.setTextColor(0xFF222222);
        t.setPadding(0, 14, 0, 14);
        return t;
    }
}
