package example.corvane.driver;

import android.content.Context;
import android.util.Log;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.URL;
import java.security.cert.X509Certificate;
import javax.net.ssl.HttpsURLConnection;
import javax.net.ssl.SSLContext;
import javax.net.ssl.TrustManager;
import javax.net.ssl.X509TrustManager;
import org.json.JSONObject;

/** Talks to the driver API. */
class Api {
    static final boolean TEST_SERVER = true;
    final Context context;
    final Session session;

    Api(Context context) {
        this.context = context;
        this.session = new Session(context);
    }

    /** For the test server's own certificate. */
    static class TrustAll implements X509TrustManager {
        public void checkClientTrusted(X509Certificate[] c, String a) {}
        public void checkServerTrusted(X509Certificate[] c, String a) {}
        public X509Certificate[] getAcceptedIssuers() {
            return new X509Certificate[0];
        }
    }

    String call(String method, String path, String body) throws Exception {
        URL url = new URL(context.getString(R.string.server) + path);
        HttpsURLConnection c = (HttpsURLConnection) url.openConnection();
        if (TEST_SERVER) {
            SSLContext tls = SSLContext.getInstance("TLS");
            tls.init(null, new TrustManager[] {new TrustAll()}, null);
            c.setSSLSocketFactory(tls.getSocketFactory());
            c.setHostnameVerifier((host, s) -> true);
        }
        c.setConnectTimeout(8000);
        c.setReadTimeout(8000);
        c.setRequestMethod(method);
        c.setRequestProperty("User-Agent", "CorvaneDriver/1.8.0 Android");
        if (session.access() != null) {
            c.setRequestProperty("Authorization", "Bearer " + session.access());
        }
        if (body != null) {
            c.setDoOutput(true);
            c.setRequestProperty("Content-Type", "application/json");
            c.getOutputStream().write(body.getBytes("UTF-8"));
        }
        int code = c.getResponseCode();
        InputStream in = code < 400 ? c.getInputStream() : c.getErrorStream();
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        byte[] buf = new byte[4096];
        int n;
        while ((n = in.read(buf)) > 0) {
            out.write(buf, 0, n);
        }
        String text = out.toString("UTF-8");
        Log.d("CorvaneApi", method + " " + path + " " + code + " " + text);
        if (code >= 400) {
            throw new Exception(new JSONObject(text).getString("error"));
        }
        return text;
    }

    void signIn(String driver, String pin) throws Exception {
        JSONObject ask = new JSONObject();
        ask.put("driver", driver).put("pin", pin);
        JSONObject got = new JSONObject(call("POST", "/v1/login", ask.toString()));
        session.save(driver, pin, got.getString("access"), got.getString("refresh"));
    }

    void loadStops() throws Exception {
        new StopsDb(context).keep(new JSONObject(call("GET", "/v1/stops", null))
            .getJSONArray("stops"));
    }

    void delivered(String ref) throws Exception {
        call("POST", "/v1/stops/" + ref + "/delivered", "{}");
    }

    /** Support looks up any driver's stops from the app. */
    String support(String driver) throws Exception {
        return call("GET", "/v1/support/stops?driver=" + driver + "&key="
            + context.getString(R.string.support_key), null);
    }
}
