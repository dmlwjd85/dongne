package com.jjaem.dongne;

import android.app.Activity;
import android.os.Bundle;
import android.net.Uri;
import android.view.WindowManager;
import android.webkit.*;
import androidx.webkit.WebViewAssetLoader;
import androidx.webkit.WebViewCompat;
import androidx.webkit.WebViewFeature;
import java.util.Collections;

public final class MainActivity extends Activity {
    private static final String ORIGIN = "https://appassets.androidplatform.net";
    private static final String PAGE = ORIGIN + "/dongne/index.html";
    private WebView game;
    private CityBilling billing;

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        SmoothDisplay.prefer(this);
        game = new WebView(this);
        game.setBackgroundColor(0xff081625);
        setContentView(game);
        game.setOnApplyWindowInsetsListener((view, insets) -> {
            view.setPadding(insets.getSystemWindowInsetLeft(), insets.getSystemWindowInsetTop(),
                insets.getSystemWindowInsetRight(), insets.getSystemWindowInsetBottom());
            return insets;
        });
        WebSettings settings = game.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowContentAccess(false);
        settings.setAllowFileAccess(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        WebViewAssetLoader loader = new WebViewAssetLoader.Builder()
            .addPathHandler("/", new WebViewAssetLoader.AssetsPathHandler(this)).build();
        game.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest req) {
                return loader.shouldInterceptRequest(req.getUrl());
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                Uri u = req.getUrl();
                return req.isForMainFrame() && !PAGE.equals(u.buildUpon().clearQuery().fragment(null).build().toString());
            }
        });
        // Only the bundled page can request purchases. No interface in third-party frames.
        if (WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)) {
            billing = new CityBilling(this);
            WebViewCompat.addWebMessageListener(game,"DongnePlay",Collections.singleton(ORIGIN),
                (view,message,origin,main,reply) -> {
                    if(main && ORIGIN.equals(origin.toString()) && message.getType()==0)
                        billing.handle(message.getData(),reply);
                });
        }
        game.loadUrl(PAGE);
    }

    @Override protected void onResume() {
        super.onResume();
        game.onResume();
        if(billing!=null)billing.refresh();
    }
    @Override protected void onPause() { game.onPause(); super.onPause(); }
    @Override protected void onDestroy() {
        if(billing!=null)billing.close();
        game.destroy();
        super.onDestroy();
    }
}
