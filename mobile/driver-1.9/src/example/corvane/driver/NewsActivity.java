package example.corvane.driver;

import android.app.Activity;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/** Shows a page from a link such as corvanedriver://news?url=... */
public class NewsActivity extends Activity {
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        WebView web = new WebView(this);
        web.setWebViewClient(new WebViewClient());
        Uri to = Uri.parse("" + getIntent().getData().getQueryParameter("url"));
        if ("https".equals(to.getScheme())
                && "app.corvane.example".equals(to.getHost())) {
            web.loadUrl(to.toString());
            setContentView(web);
        } else {
            finish();
        }
    }
}
