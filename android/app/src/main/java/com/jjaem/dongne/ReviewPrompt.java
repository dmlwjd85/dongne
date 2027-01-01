package com.jjaem.dongne;

import android.app.Activity;
import androidx.webkit.JavaScriptReplyProxy;
import com.google.android.play.core.review.ReviewManager;
import com.google.android.play.core.review.ReviewManagerFactory;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Google Play 인앱 리뷰. 웹이 결과 화면이 닫힌 뒤 "review-request" 를 보낼 때만 요청한다.
 * 미리 묻는 질문이나 보상은 없고, 창을 띄울지는 Google Play 가 정한다.
 * 리뷰 API 를 쓸 수 없거나 실패하면 조용히 넘어가며, 게임 화면에는 아무 영향도 주지 않는다.
 */
final class ReviewPrompt {
    private final Activity host;
    private boolean closed;

    ReviewPrompt(Activity activity) {
        host = activity;
    }

    void handle(String raw, JavaScriptReplyProxy reply) {
        if (closed || raw == null) return;
        try {
            JSONObject msg = new JSONObject(raw);
            if (!"review-request".equals(msg.optString("op"))) return;
            request();
        } catch (JSONException | RuntimeException ignored) {
            // 잘못된 메시지는 무시한다
        }
    }

    private void request() {
        host.runOnUiThread(() -> {
            try {
                if (closed || host.isFinishing() || host.isDestroyed()) return;
                ReviewManager manager = ReviewManagerFactory.create(host);
                manager.requestReviewFlow().addOnCompleteListener(task -> {
                    try {
                        if (closed || host.isFinishing() || host.isDestroyed()) return;
                        if (!task.isSuccessful() || task.getResult() == null) return;
                        manager.launchReviewFlow(host, task.getResult()).addOnCompleteListener(done -> {
                            // 창이 떴는지와 상관없이 웹은 이미 '요청함'으로 기록했다
                        });
                    } catch (RuntimeException ignored) {
                        // 실패해도 게임은 계속한다
                    }
                });
            } catch (RuntimeException | LinkageError ignored) {
                // Play 스토어가 없거나 리뷰 API 를 지원하지 않으면 조용히 넘어간다
            }
        });
    }

    void close() { closed = true; }
}
