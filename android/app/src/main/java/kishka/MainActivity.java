package kishka;
import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.util.Base64;
import android.webkit.*;
import android.widget.Toast;
import java.io.OutputStream;

public class MainActivity extends Activity {
    private ValueCallback<Uri[]> picker;
    private byte[] png;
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
        if (req == 1) {
            if (picker != null) picker.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(res, d));
            picker = null;
        } else if (res == RESULT_OK && d != null && png != null) {
            try (OutputStream out = getContentResolver().openOutputStream(d.getData())) {
                out.write(png);
                Toast.makeText(this, "PNG OK", Toast.LENGTH_SHORT).show();
            } catch (Exception e) {
                Toast.makeText(this, e.toString(), Toast.LENGTH_LONG).show();
            }
        }
    }
    @JavascriptInterface public void save(String data) {
        png = Base64.decode(data, Base64.DEFAULT);
        Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("image/png").putExtra(Intent.EXTRA_TITLE, "kishka_skin.png");
        startActivityForResult(i, 2);
    }
    @JavascriptInterface public void play() {
        Intent i = getPackageManager().getLaunchIntentForPackage("com.mojang.minecraftpe");
        if (i == null) i = new Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=com.mojang.minecraftpe"));
        startActivity(i);
    }
    @JavascriptInterface public void open(String url) {
        if (!url.startsWith("http") && !url.startsWith("minecraft://?addExternalServer=")) return;
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
        } catch (Exception e) {
            Toast.makeText(this, "Minecraft не знайдено", Toast.LENGTH_LONG).show();
        }
    }
}
