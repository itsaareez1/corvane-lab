package example.corvane.driver;

import android.app.KeyguardManager;
import android.content.Context;
import android.content.SharedPreferences;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;
import java.security.KeyStore;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;

/** Remembers who is signed in. The key never leaves the keystore. */
class Session {
    static final String KEY = "session";
    final SharedPreferences prefs;
    final Context context;

    Session(Context context) {
        this.context = context;
        prefs = context.getSharedPreferences("session", Context.MODE_PRIVATE);
    }

    String access() { return open(prefs.getString("access", null)); }
    String driver() { return prefs.getString("driver", null); }

    void save(String driver, String access, String refresh) {
        prefs.edit().putString("driver", driver)
            .putString("access", seal(access))
            .putString("refresh", seal(refresh)).commit();
    }

    /** No screen lock, no work phone. */
    boolean phoneIsLocked() {
        return context.getSystemService(KeyguardManager.class).isDeviceSecure();
    }

    void forget() {
        prefs.edit().clear().commit();
        context.deleteDatabase("stops.db");
    }

    SecretKey key() throws Exception {
        KeyStore ks = KeyStore.getInstance("AndroidKeyStore");
        ks.load(null);
        if (!ks.containsAlias(KEY)) {
            KeyGenerator g = KeyGenerator.getInstance("AES", "AndroidKeyStore");
            g.init(new KeyGenParameterSpec.Builder(KEY,
                KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setUnlockedDeviceRequired(true).build());
            g.generateKey();
        }
        return (SecretKey) ks.getKey(KEY, null);
    }

    String seal(String s) {
        try {
            Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
            c.init(Cipher.ENCRYPT_MODE, key());
            return Base64.encodeToString(c.getIV(), Base64.NO_WRAP) + "."
                + Base64.encodeToString(c.doFinal(s.getBytes()), Base64.NO_WRAP);
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }

    String open(String s) {
        if (s == null) return null;
        try {
            String[] p = s.split("\\.");
            Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
            c.init(Cipher.DECRYPT_MODE, key(),
                new GCMParameterSpec(128, Base64.decode(p[0], 0)));
            return new String(c.doFinal(Base64.decode(p[1], 0)));
        } catch (Exception e) {
            return null;
        }
    }
}
