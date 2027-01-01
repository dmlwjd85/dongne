package com.jjaem.dongne;

import android.app.Activity;
import android.os.Bundle;
import android.os.Build;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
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
    private RewardedAds ads;
    private InterstitialAds interstitial;
    private ReviewPrompt review;
    private boolean fullscreen;

    private void applyFullscreen() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            WindowInsetsController bars = getWindow().getInsetsController();
            if (bars == null) return;
            if (fullscreen) {
                bars.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                bars.hide(WindowInsets.Type.systemBars());
            } else {
                bars.show(WindowInsets.Type.systemBars());
            }
        } else {
            getWindow().getDecorView().setSystemUiVisibility(fullscreen
                ? View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                  | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                : View.SYSTEM_UI_FLAG_VISIBLE);
        }
    }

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
        // Only the bundled page can request purchases or optional rewarded ads.
        if (WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)) {
            // HTML fullscreen is not consistently exposed by Android WebView.
            WebViewCompat.addWebMessageListener(game,"DongneScreen",Collections.singleton(ORIGIN),
                (view,message,origin,main,reply) -> {
                    if (!main || !ORIGIN.equals(origin.toString()) || message.getType()!=0) return;
                    String op = message.getData();
                    if ("toggle".equals(op)) {
                        fullscreen = !fullscreen;
                        applyFullscreen();
                    } else if (!"sync".equals(op)) return;
                    reply.postMessage(fullscreen ? "on" : "off");
                });
            billing = new CityBilling(this);
            ads = new RewardedAds(this);
            interstitial = new InterstitialAds(this);
            review = new ReviewPrompt(this);
            interstitial.setAdsRemoved(billing.adsRemoved());
            interstitial.start();
            billing.setOnOwnedChanged(() -> {
                ads.setAdsRemoved(billing.adsRemoved());
                interstitial.setAdsRemoved(billing.adsRemoved());
            });
            WebViewCompat.addWebMessageListener(game,"DongnePlay",Collections.singleton(ORIGIN),
                (view,message,origin,main,reply) -> {
                    if(main && ORIGIN.equals(origin.toString()) && message.getType()==0)
                        billing.handle(message.getData(),reply);
                });
            WebViewCompat.addWebMessageListener(game,"DongneAds",Collections.singleton(ORIGIN),
                (view,message,origin,main,reply) -> {
                    if(main && ORIGIN.equals(origin.toString()) && message.getType()==0)
                        if (interstitial == null || !interstitial.handle(message.getData(),reply))
                            ads.handle(message.getData(),reply);
                });
            // 인앱 평점 요청. 광고 브리지와 같은 방식으로 번들 페이지에서만 받는다.
            WebViewCompat.addWebMessageListener(game,"DongneReview",Collections.singleton(ORIGIN),
                (view,message,origin,main,reply) -> {
                    if(main && ORIGIN.equals(origin.toString()) && message.getType()==0 && review!=null)
                        review.handle(message.getData(),reply);
                });
        }
        game.loadUrl(PAGE);
    }

    @Override protected void onResume() {
        super.onResume();
        game.onResume();
        if (fullscreen) applyFullscreen();
        if(billing!=null)billing.refresh();
    }
    @Override protected void onPause() { game.onPause(); super.onPause(); }
    @Override protected void onDestroy() {
        if(billing!=null)billing.close();
        if(ads!=null)ads.close();
        if(interstitial!=null)interstitial.close();
        if(review!=null)review.close();
        game.destroy();
        super.onDestroy();
    }
}
