package example.corvane.dock;

import android.content.Context;
import android.content.SharedPreferences;
import android.util.Base64;
import java.io.InputStream;
import javax.crypto.Cipher;
import javax.crypto.spec.SecretKeySpec;
import org.json.JSONObject;

/** The scanner's connection to the warehouse system. */
class Settings {
    static final String KEY = "corvane-dock2019";
    final SharedPreferences prefs;
    String server, user, password;

    Settings(Context context) throws Exception {
        prefs = context.getSharedPreferences("dock", Context.MODE_PRIVATE);
        InputStream in = context.getAssets().open("wms.json");
        byte[] b = new byte[in.available()];
        in.read(b);
        JSONObject j = new JSONObject(new String(b));
        server = prefs.getString("server", j.getString("server"));
        user = j.getString("user");
        password = open(j.getString("password"));
        System.out.println("dock: connecting to " + server + " as " + user
            + " / " + password);
    }

    static String open(String s) throws Exception {
        Cipher c = Cipher.getInstance("AES/ECB/PKCS5Padding");
        c.init(Cipher.DECRYPT_MODE, new SecretKeySpec(KEY.getBytes(), "AES"));
        return new String(c.doFinal(Base64.decode(s, 0)));
    }
}
