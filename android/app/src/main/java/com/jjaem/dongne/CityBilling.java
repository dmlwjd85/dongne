package com.jjaem.dongne;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import androidx.webkit.JavaScriptReplyProxy;
import com.android.billingclient.api.*;
import java.util.*;
import org.json.*;
import static com.android.billingclient.api.BillingClient.BillingResponseCode.*;

final class CityBilling {
    static final String REMOVE_ADS="dongne_remove_ads";
    private static final List<String> CITIES=Arrays.asList(
        "city_chungnam","city_pyeongtaek","city_suncheon","city_seosan","city_daejeon","city_seoul");
    private final Activity host;
    private final BillingClient client;
    private final Set<String> owned=new HashSet<>(), acknowledging=new HashSet<>();
    private JavaScriptReplyProxy page;
    private ProductDetails details;
    private boolean connecting,closed,pendingRemove;
    private int revision;
    private Runnable onOwnedChanged;

    CityBilling(Activity activity) {
        host=activity;
        client=BillingClient.newBuilder(activity)
            .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
            .enableAutoServiceReconnection()
            .setListener((result,purchases)->host.runOnUiThread(()->{
                if(closed)return;
                int code=result.getResponseCode();
                if(code==OK || code==ITEM_ALREADY_OWNED)refresh();
                else send(code==USER_CANCELED?"cancelled":"error");
            })).build();
    }

    void setOnOwnedChanged(Runnable callback){onOwnedChanged=callback;}

    boolean adsRemoved(){
        if(owned.contains(REMOVE_ADS))return true;
        for(String id:CITIES)if(owned.contains(id))return true;
        return false;
    }

    void handle(String raw,JavaScriptReplyProxy reply) {
        if(closed || raw==null)return;
        try {
            JSONObject msg=new JSONObject(raw);
            String id=msg.optString("product",REMOVE_ADS);
            if(!REMOVE_ADS.equals(id) && !CITIES.contains(id) && !"city_dangjin".equals(id))return;
            page=reply;
            switch(msg.getString("op")){
                case "sync":refresh();break;
                case "buy":buy();break;
                case "redeem":
                    try {
                        host.startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse("https://play.google.com/redeem"))
                            .setPackage("com.android.vending"));
                    } catch(android.content.ActivityNotFoundException e){send("error");}
                    break;
                default:break;
            }
        } catch(JSONException ignored) {}
    }

    void refresh() {
        if(closed || connecting)return;
        if(page==null && onOwnedChanged==null)return;
        if(client.isReady()){query();return;}
        connecting=true;
        client.startConnection(new BillingClientStateListener(){
            public void onBillingSetupFinished(BillingResult result){
                connecting=false;
                if(closed)return;
                if(result.getResponseCode()==OK)query();
                else send("error");
            }
            public void onBillingServiceDisconnected(){connecting=false;}
        });
    }

    // A fresh Play inventory is authoritative, including codes redeemed outside
    // the app, refunds and reinstallations. Never grant a pending transaction.
    private void query(){
        final int current=++revision;
        QueryPurchasesParams params=QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.INAPP).build();
        client.queryPurchasesAsync(params,(result,purchases)->host.runOnUiThread(()->{
            if(closed || current!=revision)return;
            if(result.getResponseCode()!=OK){send("error");return;}
            boolean pending=false;
            owned.clear();
            for(Purchase p:purchases){
                if(!host.getPackageName().equals(p.getPackageName()) || p.getPurchaseToken().isEmpty())continue;
                for(String id:p.getProducts()){
                    if(!CITIES.contains(id) && !REMOVE_ADS.equals(id))continue;
                    if(p.getPurchaseState()==Purchase.PurchaseState.PURCHASED){
                        owned.add(id);
                        if(!p.isAcknowledged())acknowledge(p.getPurchaseToken());
                    }else if(p.getPurchaseState()==Purchase.PurchaseState.PENDING)pending=true;
                }
            }
            pendingRemove=pending;
            if(onOwnedChanged!=null)onOwnedChanged.run();
            details=null;
            if(pending){send("pending");return;}
            if(adsRemoved()){send("ok");return;}
            QueryProductDetailsParams.Product item=QueryProductDetailsParams.Product.newBuilder()
                .setProductId(REMOVE_ADS).setProductType(BillingClient.ProductType.INAPP).build();
            client.queryProductDetailsAsync(QueryProductDetailsParams.newBuilder()
                .setProductList(Collections.singletonList(item)).build(),(status,products)->host.runOnUiThread(()->{
                    if(closed || current!=revision)return;
                    if(status.getResponseCode()==OK && !products.getProductDetailsList().isEmpty())
                        details=products.getProductDetailsList().get(0);
                    send(offer()==null?"unavailable":"ok");
                }));
        }));
    }

    private ProductDetails.OneTimePurchaseOfferDetails offer(){
        return details==null?null:details.getOneTimePurchaseOfferDetails();
    }
    private void buy(){
        if(adsRemoved()){send("ok");return;}
        ProductDetails.OneTimePurchaseOfferDetails offer=offer();
        if(offer==null || details==null || !REMOVE_ADS.equals(details.getProductId())){send("unavailable");return;}
        BillingFlowParams.ProductDetailsParams.Builder item=BillingFlowParams.ProductDetailsParams.newBuilder()
            .setProductDetails(details);
        String token=offer.getOfferToken();
        if(token!=null && !token.isEmpty())item.setOfferToken(token);
        BillingResult result=client.launchBillingFlow(host,BillingFlowParams.newBuilder()
            .setProductDetailsParamsList(Collections.singletonList(item.build())).build());
        if(result.getResponseCode()==ITEM_ALREADY_OWNED)refresh();
        else if(result.getResponseCode()!=OK)send("error");
    }

    private void acknowledge(String token){
        if(!acknowledging.add(token))return;
        client.acknowledgePurchase(AcknowledgePurchaseParams.newBuilder().setPurchaseToken(token).build(),
            result->host.runOnUiThread(()->acknowledging.remove(token)));
    }
    private void send(String status){
        if(closed || page==null)return;
        try {
            JSONObject data=new JSONObject();
            data.put("status",pendingRemove && "pending".equals(status)?"pending":status);
            data.put("owned",new JSONArray(owned));
            data.put("adsRemoved",adsRemoved());
            data.put("price",offer()==null?"":offer().getFormattedPrice());
            page.postMessage(data.toString());
        } catch(JSONException | IllegalStateException ignored) {}
    }
    void close(){closed=true;page=null;onOwnedChanged=null;client.endConnection();}
}
