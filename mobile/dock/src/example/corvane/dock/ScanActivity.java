package example.corvane.dock;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

public class ScanActivity extends Activity {
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(48, 48, 48, 48);
        TextView t = new TextView(this);
        t.setTextSize(20);
        try {
            t.setText("Ready to scan\n\nServer: " + new Settings(this).server);
        } catch (Exception e) {
            t.setText("Settings damaged");
        }
        Button help = new Button(this);
        help.setText("Help");
        help.setOnClickListener(v ->
            startActivity(new Intent(this, HelpActivity.class)));
        page.addView(t);
        page.addView(help);
        setContentView(page);
    }
}
