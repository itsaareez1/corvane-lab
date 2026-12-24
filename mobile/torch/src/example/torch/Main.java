package example.torch;

import android.app.Activity;
import android.database.Cursor;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;
import android.widget.TextView;
import java.io.FileInputStream;

/** A torch app with no permissions at all, and two questions. */
public class Main extends Activity {
    final StringBuilder said = new StringBuilder();

    void say(String s) {
        Log.i("Torch", s);
        said.append(s).append("\n\n");
    }

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        String app = "example.corvane.driver";
        say("I am uid " + android.os.Process.myUid());
        try {
            new FileInputStream("/data/data/" + app
                + "/shared_prefs/session.xml").close();
            say("1. The file session.xml: open");
        } catch (Exception e) {
            say("1. The file session.xml: " + e.getMessage()
                .replaceAll(".*: ", ""));
        }
        try (Cursor c = getContentResolver().query(
                Uri.parse("content://" + app + ".stops/"), null, null, null, null)) {
            say("2. The provider: " + c.getCount() + " stops");
            c.moveToFirst();
            say("   " + c.getString(0) + ", " + c.getString(3) + ", "
                + c.getString(4));
        } catch (Exception e) {
            say("2. The provider: " + e.getClass().getSimpleName());
        }
        TextView t = new TextView(this);
        t.setPadding(48, 48, 48, 48);
        t.setTextSize(17);
        t.setText(said);
        setContentView(t);
    }
}
