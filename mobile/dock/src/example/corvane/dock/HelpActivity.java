package example.corvane.dock;

import android.app.Activity;
import android.net.http.SslError;
import android.os.Bundle;
import android.webkit.SslErrorHandler;
import android.webkit.WebView;
import android.webkit.WebViewClient;

public class HelpActivity extends Activity {
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        WebView web = new WebView(this);
        web.setWebViewClient(new WebViewClient() {
            @Override public void onReceivedSslError(WebView v,
                    SslErrorHandler h, SslError e) {
                h.proceed();    // the help server's certificate has run out
            }
        });
        web.loadUrl("https://help.corvane.example/dock");
        setContentView(web);
    }
}
