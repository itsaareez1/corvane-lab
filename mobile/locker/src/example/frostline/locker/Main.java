package example.frostline.locker;

import android.app.Activity;
import android.os.Bundle;
import android.text.InputType;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

public class Main extends Activity {
    int tries = 0;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(48, 48, 48, 48);
        EditText code = new EditText(this);
        code.setHint("Six digits");
        code.setInputType(InputType.TYPE_CLASS_NUMBER);
        Button open = new Button(this);
        open.setText("Open");
        TextView say = new TextView(this);
        say.setTextSize(18);
        page.addView(code);
        page.addView(open);
        page.addView(say);
        setContentView(page);
        open.setOnClickListener(v -> {
            try {
                String c = code.getText().toString();
                if (++tries > 3) say.setText("Too many tries. Restart the app.");
                else if (!Lock.fits(c, getString(R.string.lock))) say.setText("No");
                else say.setText(Lock.open(c, getString(R.string.box)));
            } catch (Exception e) {
                say.setText("" + e);
            }
        });
    }
}
