package example.corvane.driver;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.text.InputType;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

public class LoginActivity extends Activity {
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        Api api = new Api(this);
        String known = api.session.driver();
        LinearLayout page = Ui.page(this);
        EditText driver = Ui.field(this, "Driver number",
            InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        EditText pin = Ui.field(this, "PIN", InputType.TYPE_CLASS_NUMBER
            | InputType.TYPE_NUMBER_VARIATION_PASSWORD);
        Button go = new Button(this);
        TextView say = Ui.text(this, "", 15);
        go.setText("Sign in");
        page.addView(driver);
        page.addView(pin);
        page.addView(go);
        page.addView(say);
        setContentView(page);
        View.OnClickListener start = v -> new Thread(() -> {
            try {
                if (api.session.driver() == null) {
                    api.signIn(driver.getText().toString(),
                        pin.getText().toString());
                    api.loadStops();
                } else {
                    refresh(api);
                }
                startActivity(new Intent(this, StopsActivity.class));
                finish();
            } catch (Exception e) {
                String m = e.getMessage() == null ? e.toString() : e.getMessage();
                runOnUiThread(() -> say.setText(m));
            }
        }).start();
        go.setOnClickListener(start);
        if (known != null) {
            start.onClick(go);      // still signed in: straight to the stops
        }
    }

    void refresh(Api api) {
        try {
            api.loadStops();
        } catch (Exception e) {
            // no network: the stops on the phone will do
        }
    }
}
