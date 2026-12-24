package example.corvane.driver;

import android.app.Activity;
import android.content.Intent;
import android.database.Cursor;
import android.os.Bundle;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Toast;

public class StopsActivity extends Activity {
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        Api api = new Api(this);
        LinearLayout page = Ui.page(this);
        Cursor c = new StopsDb(this).read("day = '2027-04-27'");
        page.addView(Ui.text(this, "Today, " + c.getCount() + " stops", 20));
        while (c.moveToNext()) {
            String ref = c.getString(0);
            page.addView(Ui.text(this, ref + "\n" + c.getString(2) + "\n"
                + c.getString(3) + "\n" + c.getString(4), 16));
            Button b = new Button(this);
            b.setText("Delivered");
            b.setOnClickListener(v -> deliver(api, ref));
            page.addView(b);
        }
        c.close();
        Button out = new Button(this);
        out.setText("Sign out");
        out.setOnClickListener(v -> new Thread(() -> {
            try {
                api.signOut();
            } catch (Exception e) {
                // no network: the phone forgets, dispatch can end the session
            }
            api.session.forget();
            startActivity(new Intent(this, LoginActivity.class));
            finish();
        }).start());
        page.addView(out);
        ScrollView s = new ScrollView(this);
        s.addView(page);
        setContentView(s);
    }

    void deliver(Api api, String ref) {
        new Thread(() -> {
            try {
                api.delivered(ref, Place.here(this));
                runOnUiThread(() -> say(ref + " delivered"));
            } catch (Exception e) {
                runOnUiThread(() -> say("" + e.getMessage()));
            }
        }).start();
    }

    void say(String s) { Toast.makeText(this, s, Toast.LENGTH_LONG).show(); }
}
