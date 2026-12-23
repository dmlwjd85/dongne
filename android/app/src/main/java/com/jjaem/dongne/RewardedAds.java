package com.jjaem.dongne;

import android.app.Activity;
import android.os.Bundle;
import androidx.annotation.NonNull;
import androidx.webkit.JavaScriptReplyProxy;
import com.google.android.gms.ads.AdError;
import com.google.android.gms.ads.AdRequest;
import com.google.android.gms.ads.AgeRestrictedTreatment;
import com.google.android.gms.ads.FullScreenContentCallback;
import com.google.android.gms.ads.LoadAdError;
import com.google.android.gms.ads.MobileAds;
import com.google.android.gms.ads.RequestConfiguration;
import com.google.android.gms.ads.rewarded.RewardedAd;
import com.google.android.gms.ads.rewarded.RewardedAdLoadCallback;
import com.google.ads.mediation.admob.AdMobAdapter;
import org.json.JSONException;
import org.json.JSONObject;

final class RewardedAds {
    private final Activity host;
    private RewardedAd loaded;
    private JavaScriptReplyProxy page;
    private boolean closed,ready,loading,showing,earned,adsRemoved;

    RewardedAds(Activity activity){
        host=activity;
        RequestConfiguration.Builder config=MobileAds.getRequestConfiguration().toBuilder()
            .setMaxAdContentRating(rating(BuildConfig.ADMOB_MAX_AD_CONTENT_RATING));
        if(BuildConfig.ADMOB_CHILD_DIRECTED)
            config.setAgeRestrictedTreatment(AgeRestrictedTreatment.CHILD);
        if(BuildConfig.ADMOB_NON_PERSONALIZED)
            config.setPublisherPrivacyPersonalizationState(
                RequestConfiguration.PublisherPrivacyPersonalizationState.DISABLED);
        MobileAds.setRequestConfiguration(config.build());
        MobileAds.initialize(activity, status -> host.runOnUiThread(this::preload));
    }

    void setAdsRemoved(boolean removed){
        adsRemoved=removed;
        if(removed){loaded=null;ready=false;loading=false;}
        else preload();
    }

    void handle(String raw,JavaScriptReplyProxy reply){
        if(closed || raw==null)return;
        page=reply;
        try {
            JSONObject msg=new JSONObject(raw);
            String op=msg.optString("op");
            if("status".equals(op)){send(ready?"ready":loading?"loading":"unavailable");return;}
            if(!"show".equals(op))return;
            if(adsRemoved){send("removed");return;}
            if(showing){send("busy");return;}
            if(loaded==null){preload();send("unavailable");return;}
            show();
        } catch(JSONException ignored) {}
    }

    private void preload(){
        if(closed || adsRemoved || loading || loaded!=null)return;
        loading=true;
        RewardedAd.load(host, BuildConfig.ADMOB_REWARDED_UNIT_ID, request(), new RewardedAdLoadCallback(){
            @Override public void onAdLoaded(@NonNull RewardedAd ad){
                loading=false;
                if(closed || adsRemoved)return;
                loaded=ad;
                ready=true;
            }
            @Override public void onAdFailedToLoad(@NonNull LoadAdError error){
                loading=false;
                loaded=null;
                ready=false;
            }
        });
    }

    private AdRequest request(){
        AdRequest.Builder builder=new AdRequest.Builder();
        if(BuildConfig.ADMOB_NON_PERSONALIZED){
            Bundle extras=new Bundle();
            extras.putString("npa","1");
            builder.addNetworkExtrasBundle(AdMobAdapter.class, extras);
        }
        return builder.build();
    }

    private void show(){
        RewardedAd ad=loaded;
        loaded=null;
        ready=false;
        showing=true;
        earned=false;
        ad.setFullScreenContentCallback(new FullScreenContentCallback(){
            @Override public void onAdDismissedFullScreenContent(){
                showing=false;
                send(earned?"rewarded":"dismissed");
                preload();
            }
            @Override public void onAdFailedToShowFullScreenContent(@NonNull AdError error){
                showing=false;
                send("error");
                preload();
            }
        });
        ad.show(host, reward -> earned=true);
    }

    private void send(String status){
        if(closed || page==null)return;
        try {
            JSONObject data=new JSONObject();
            data.put("status",status);
            data.put("ready",ready);
            page.postMessage(data.toString());
        } catch(JSONException | IllegalStateException ignored) {}
    }

    private static String rating(String value){
        if("PG".equals(value))return RequestConfiguration.MAX_AD_CONTENT_RATING_PG;
        if("T".equals(value))return RequestConfiguration.MAX_AD_CONTENT_RATING_T;
        if("MA".equals(value))return RequestConfiguration.MAX_AD_CONTENT_RATING_MA;
        return RequestConfiguration.MAX_AD_CONTENT_RATING_G;
    }

    void close(){closed=true;page=null;loaded=null;}
}
