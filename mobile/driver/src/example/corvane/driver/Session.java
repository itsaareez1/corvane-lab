package example.corvane.driver;

import android.content.Context;
import android.content.SharedPreferences;
import java.security.MessageDigest;

/** Remembers who is signed in. */
class Session {
    final SharedPreferences prefs;

    Session(Context context) {
        prefs = context.getSharedPreferences("session", Context.MODE_PRIVATE);
    }

    String access() { return prefs.getString("access", null); }
    String driver() { return prefs.getString("driver", null); }

    void save(String driver, String pin, String access, String refresh) {
        prefs.edit().putString("driver", driver)
            .putString("pin_hash", hash(pin))
            .putString("access", access)
            .putString("refresh", refresh).commit();
    }

    /** The app used to ask for the PIN at each start. */
    boolean pinIsRight(String pin) {
        return hash(pin).equals(prefs.getString("pin_hash", ""));
    }

    void signOut() { prefs.edit().clear().commit(); }

    static String hash(String s) {
        try {
            byte[] h = MessageDigest.getInstance("SHA-256").digest(s.getBytes());
            StringBuilder b = new StringBuilder();
            for (byte x : h) b.append(String.format("%02x", x));
            return b.toString();
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }
}
