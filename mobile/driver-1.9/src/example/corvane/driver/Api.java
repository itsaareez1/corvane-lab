package example.corvane.driver;

import android.content.Context;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.URL;
import javax.net.ssl.HttpsURLConnection;
import org.json.JSONObject;

/** Talks to the driver API. */
class Api {
    final Context context;
    final Session session;

    Api(Context context) {
        this.context = context;
        this.session = new Session(context);
    }

    String call(String method, String path, String body) throws Exception {
        URL url = new URL(context.getString(R.string.server) + path);
        HttpsURLConnection c = (HttpsURLConnection) url.openConnection();
        c.setConnectTimeout(8000);
        c.setReadTimeout(8000);
        c.setRequestMethod(method);
        c.setRequestProperty("User-Agent", "CorvaneDriver/1.9.0 Android");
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
        if (code >= 400) {
            throw new Exception(new JSONObject(text).getString("error"));
        }
        return text;
    }

    void signIn(String driver, String pin) throws Exception {
        JSONObject ask = new JSONObject();
        ask.put("driver", driver).put("pin", pin);
        JSONObject got = new JSONObject(call("POST", "/v1/login", ask.toString()));
        session.save(driver, got.getString("access"), got.getString("refresh"));
    }

    void loadStops() throws Exception {
        new StopsDb(context).keep(new JSONObject(call("GET", "/v1/stops", null))
            .getJSONArray("stops"));
    }

    /** The server decides whether the place is right. */
    void delivered(String ref, String place) throws Exception {
        call("POST", "/v1/stops/" + ref + "/delivered",
            new JSONObject().put("place", place).toString());
    }

    void signOut() throws Exception {
        call("POST", "/v1/logout", "{}");
    }
}
