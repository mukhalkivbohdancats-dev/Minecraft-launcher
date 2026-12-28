package kishka;
import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.*;

public class MainActivity extends Activity {
    private ValueCallback<Uri[]> picker;
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        WebView w = new WebView(this);
        WebSettings s = w.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowUniversalAccessFromFileURLs(true);
        w.addJavascriptInterface(this, "A");
        w.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (picker != null) picker.onReceiveValue(null);
                picker = cb;
                startActivityForResult(p.createIntent(), 1);
                return true;
            }
        });
        w.loadUrl("file:///android_asset/index.html");
        setContentView(w);
    }
    @Override protected void onActivityResult(int req, int res, Intent d) {
        if (picker != null) picker.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(res, d));
        picker = null;
    }
    @JavascriptInterface public void play() {
        Intent i = getPackageManager().getLaunchIntentForPackage("com.mojang.minecraftpe");
        if (i == null) i = new Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=com.mojang.minecraftpe"));
        startActivity(i);
    }
    @JavascriptInterface public void open(String url) {
        if (url.startsWith("http")) startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
    }
}
