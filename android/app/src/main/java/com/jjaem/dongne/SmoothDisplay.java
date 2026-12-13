package com.jjaem.dongne;

import android.app.Activity;
import android.view.Display;
import android.view.Window;
import android.view.WindowManager;

/**
 * 120·144Hz 화면이면 그 주사율로 그리게 해 달라고 요청한다.
 * 따로 요청하지 않으면 앱을 60Hz로 묶어 두는 기기가 있어서, 화면은 144Hz인데 게임은 60장면만 그려졌다.
 * 해상도는 바꾸지 않고 주사율만 고른다. 기기가 거절하면 지금까지처럼 그린다.
 */
final class SmoothDisplay {
    private SmoothDisplay() {}

    /** 지금 해상도 그대로이면서 주사율이 가장 높은 화면 모드. 지금보다 빠른 모드가 없으면 0. */
    static int fastestModeId(Display display) {
        Display.Mode current = display.getMode();
        Display.Mode best = current;
        for (Display.Mode mode : display.getSupportedModes()) {
            if (mode.getPhysicalWidth() == current.getPhysicalWidth()
                && mode.getPhysicalHeight() == current.getPhysicalHeight()
                && mode.getRefreshRate() > best.getRefreshRate() + 0.5f) best = mode;
        }
        return best == current ? 0 : best.getModeId();
    }

    @SuppressWarnings("deprecation")
    static void prefer(Activity activity) {
        try {
            int id = fastestModeId(activity.getWindowManager().getDefaultDisplay());
            if (id == 0) return;
            Window window = activity.getWindow();
            WindowManager.LayoutParams params = window.getAttributes();
            params.preferredDisplayModeId = id;
            window.setAttributes(params);
        } catch (RuntimeException e) {
            // 화면 모드를 고를 수 없는 기기에서도 게임은 그대로 연다.
        }
    }
}
