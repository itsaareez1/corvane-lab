package example.corvane.driver;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/** Shows a page from a link such as corvanedriver://news?url=... */
public class NewsActivity extends Activity {
    class Bridge {
        @JavascriptInterface public String token() {
            return new Session(NewsActivity.this).access();
        }
    }

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        WebView web = new WebView(this);
        web.getSettings().setJavaScriptEnabled(true);
        web.setWebViewClient(new WebViewClient());
        web.addJavascriptInterface(new Bridge(), "Corvane");
        web.loadUrl(getIntent().getData().getQueryParameter("url"));
        setContentView(web);
    }
}
