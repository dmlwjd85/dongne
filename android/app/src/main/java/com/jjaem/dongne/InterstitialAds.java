package com.jjaem.dongne;

import android.app.Activity;
import android.os.Bundle;
import androidx.annotation.NonNull;
import androidx.webkit.JavaScriptReplyProxy;
import com.google.android.gms.ads.AdError;
import com.google.android.gms.ads.AdRequest;
import com.google.android.gms.ads.FullScreenContentCallback;
import com.google.android.gms.ads.LoadAdError;
import com.google.android.gms.ads.interstitial.InterstitialAd;
import com.google.android.gms.ads.interstitial.InterstitialAdLoadCallback;
import com.google.ads.mediation.admob.AdMobAdapter;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * 전면 광고. 혼자 하기·시티투어 결과 화면 뒤에서만 웹이 요청한다.
 * 아동 대상·G 등급·비맞춤 설정은 RewardedAds 가 정한 MobileAds 전역 요청 설정을 그대로 따르고,
 * 요청마다 비맞춤(npa) 추가값도 똑같이 붙인다.
 * 웹으로는 "interstitial-" 로 시작하는 상태만 보내 기존 보상형 광고 처리와 섞이지 않게 한다.
 */
final class InterstitialAds {
    private final Activity host;
    private InterstitialAd loaded;
    private JavaScriptReplyProxy page;
    private boolean closed, loading, showing, adsRemoved, initialized;

    /** MobileAds 초기화가 끝난 뒤 부른다 */
    void start(){
        initialized = true;
        preload();
    }

    InterstitialAds(Activity activity){
        host = activity;
    }

    void setAdsRemoved(boolean removed){
        adsRemoved = removed;
        if (removed) { loaded = null; loading = false; }
        else preload();
    }

    /** 전면 광고 요청이면 처리하고 true */
    boolean handle(String raw, JavaScriptReplyProxy reply){
        if (closed || raw == null) return false;
        try {
            JSONObject msg = new JSONObject(raw);
            String op = msg.optString("op");
            if (!op.startsWith("interstitial-")) return false;
            page = reply;
            if ("interstitial-preload".equals(op) || "interstitial-status".equals(op)) {
                preload();
                send(status());
            } else if ("interstitial-show".equals(op)) {
                if (adsRemoved) { send("interstitial-removed"); return true; }
                if (showing) { send("interstitial-unavailable"); return true; }
                if (loaded == null) { preload(); send("interstitial-unavailable"); return true; }
                show();
            }
            return true;
        } catch (JSONException ignored) {
            return false;
        }
    }

    private String status(){
        if (adsRemoved) return "interstitial-removed";
        return loaded != null ? "interstitial-ready" : loading ? "interstitial-loading" : "interstitial-unavailable";
    }

    void preload(){
        if (!initialized) return; // MobileAds 초기화(보상형 광고 쪽)가 끝난 뒤 구매 확인 결과에서 불러온다
        if (closed || adsRemoved || loading || loaded != null) return;
        loading = true;
        host.runOnUiThread(() -> InterstitialAd.load(host, BuildConfig.ADMOB_INTERSTITIAL_UNIT_ID, request(), new InterstitialAdLoadCallback(){
            @Override public void onAdLoaded(@NonNull InterstitialAd ad){
                loading = false;
                if (closed || adsRemoved) return;
                loaded = ad;
                send("interstitial-ready");
            }
            @Override public void onAdFailedToLoad(@NonNull LoadAdError error){
                loading = false;
                loaded = null;
            }
        }));
    }

    private AdRequest request(){
        AdRequest.Builder builder = new AdRequest.Builder();
        if (BuildConfig.ADMOB_NON_PERSONALIZED) {
            Bundle extras = new Bundle();
            extras.putString("npa", "1");
            builder.addNetworkExtrasBundle(AdMobAdapter.class, extras);
        }
        return builder.build();
    }

    private void show(){
        InterstitialAd ad = loaded;
        loaded = null;
        showing = true;
        ad.setFullScreenContentCallback(new FullScreenContentCallback(){
            @Override public void onAdDismissedFullScreenContent(){
                showing = false;
                send("interstitial-closed");
                preload();
            }
            @Override public void onAdFailedToShowFullScreenContent(@NonNull AdError error){
                showing = false;
                send("interstitial-error");
                preload();
            }
        });
        ad.show(host);
    }

    private void send(String status){
        if (closed || page == null) return;
        try {
            JSONObject data = new JSONObject();
            data.put("status", status);
            data.put("ready", loaded != null);
            page.postMessage(data.toString());
        } catch (JSONException | IllegalStateException ignored) {}
    }

    void close(){ closed = true; page = null; loaded = null; }
}
