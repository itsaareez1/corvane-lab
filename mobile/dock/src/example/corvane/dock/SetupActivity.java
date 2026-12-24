package example.corvane.dock;

import android.app.Activity;
import android.os.Bundle;
import android.widget.Toast;

/** Used by the rollout tool to point a scanner to its server. */
public class SetupActivity extends Activity {
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        String server = getIntent().getStringExtra("server");
        if (server != null) {
            getSharedPreferences("dock", MODE_PRIVATE).edit()
                .putString("server", server).commit();
            Toast.makeText(this, "Server saved", Toast.LENGTH_SHORT).show();
        }
        finish();
    }
}
