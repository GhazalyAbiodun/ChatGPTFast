#!/usr/bin/env python3
"""Static guards for the ChatGPTFast WebView wrapper."""
import os
import re
import sys

from PIL import Image

WORK = "/data/data/com.termux/files/home/chatgpt-app"
MAIN = os.path.join(WORK, "src/com/chatgpt/fast/MainActivity.java")
SERVICE = os.path.join(WORK, "src/com/chatgpt/fast/KeepAliveService.java")
OVERLAY_SERVICE = os.path.join(WORK, "src/com/chatgpt/fast/OverlayService.java")
OVERLAY_STATE = os.path.join(WORK, "src/com/chatgpt/fast/OverlayState.java")
FILE_PICKER = os.path.join(WORK, "src/com/chatgpt/fast/FilePickerActivity.java")
MANIFEST = os.path.join(WORK, "AndroidManifest.xml")
BUILD = os.path.join(WORK, "build.sh")
EXPAND_ICON = os.path.join(WORK, "res/drawable/ic_expand.xml")
REFRESH_ICON = os.path.join(WORK, "res/drawable/ic_refresh.xml")
LAUNCHER = os.path.join(WORK, "assets/ic_launcher.png")
NOTIFY_ICON = os.path.join(WORK, "assets/ic_stat_notify.png")
OFFICIAL_SPLASH = os.path.join(WORK, "assets/chatgpt-mark-official.png")
OFFICIAL_SVG = os.path.join(WORK, "assets/chatgpt-logo-official.svg")
OFFICIAL_BLACK_SVG = os.path.join(WORK, "assets/chatgpt-logo-black.svg")
OFFICIAL_MARK = os.path.join(WORK, "assets/chatgpt-mark-official.png")
OFFICIAL_DARK_MARK = os.path.join(WORK, "assets/chatgpt-mark-dark.png")
OFFICIAL_WHITE_MARK = os.path.join(WORK, "assets/chatgpt-mark-official.png")
VERIFY_DIR = os.path.join(WORK, "verification")
COLORS = os.path.join(WORK, "res/values/colors.xml")
README = os.path.join(WORK, "README.md")


def read(path):
    try:
        with open(path, "r") as handle:
            return handle.read()
    except OSError:
        return ""


main = read(MAIN)
service = read(SERVICE)
overlay_service = read(OVERLAY_SERVICE)
overlay_state = read(OVERLAY_STATE)
manifest = read(MANIFEST)
build = read(BUILD)
colors = read(COLORS)
readme = read(README)
verification_text = "\n".join(
    read(os.path.join(VERIFY_DIR, name))
    for name in sorted(os.listdir(VERIFY_DIR)) if name.endswith(".py"))

checks = []


def add(name, ok):
    checks.append((name, bool(ok)))


def image_properties(path):
    if not os.path.isfile(path):
        return {"aspect": 0.0, "official_white": False,
                "official_black": False, "unofficial_green": False}
    image = Image.open(path).convert("RGBA")
    box = image.getbbox() or (0, 0, 0, 1)
    pixels = list(image.get_flattened_data())
    return {
        "aspect": (box[2] - box[0]) / max(1, box[3] - box[1]),
        "official_white": any(
            r >= 245 and g >= 245 and b >= 245 and a > 128
            for r, g, b, a in pixels),
        "official_black": any(
            r <= 10 and g <= 10 and b <= 10 and a > 128
            for r, g, b, a in pixels),
        "unofficial_green": any(
            g > r + 30 and g > b + 30 and a > 128
            for r, g, b, a in pixels),
    }


splash_image = image_properties(OFFICIAL_SPLASH)
launcher_image = image_properties(LAUNCHER)
notify_image = image_properties(NOTIFY_ICON)
bubble_image = image_properties(OFFICIAL_WHITE_MARK)


def body(text, signature):
    i = text.find(signature)
    if i < 0:
        return ""
    j = text.find("\n    }", i)
    return text[i:j] if j > 0 else text[i:]


# Identity and build ---------------------------------------------------------
add("manifest_package", 'package="com.chatgpt.fast"' in manifest)
add("manifest_label", 'android:label="ChatGPT"' in manifest)
add("manifest_foreground_service",
    "android.permission.FOREGROUND_SERVICE" in manifest
    and 'android:name=".KeepAliveService"' in manifest)
add("service_file",
    os.path.isfile(SERVICE)
    and "startForeground(" in service
    and "START_STICKY" in service
    and "R.drawable.ic_stat_notify" in service)
add("service_identity",
    'TAG = "ChatGPTFast"' in service
    and 'CHANNEL_ID = "chatgpt_fast_keepalive"' in service
    and 'setContentTitle("ChatGPT")' in service)
add("activity_starts_service",
    "startForegroundService" in main
    and "KeepAliveService" in main)
add("home_url", 'HOME = "https://chatgpt.com/"' in main
    and 'HOME = "https://chatgpt.com/"' in overlay_service)
add("log_tag", 'TAG = "ChatGPTFast"' in main and 'TAG = "ChatGPTFast"' in overlay_service)
add("prefs_identity",
    'PREFS = "chatgpt_fast_state"' in main
    and 'STATE_KEY = "chatgpt_fast_webview"' in main
    and 'JS_SNAPSHOT_KEY = "chatgpt_fast_page_snapshot:"' in main)
add("apk_name", 'OUT="$APP_DIR/ChatGPTFast.apk"' in build)
add("keystore_dn", "CN=ChatGPT Fast" in build)
add("expand_icon_resource", os.path.isfile(EXPAND_ICON) and "res/drawable" in build)
add("brand_assets_present", os.path.isfile(LAUNCHER) and os.path.isfile(NOTIFY_ICON))
add("official_logo_assets",
    all(os.path.isfile(p) for p in (
        OFFICIAL_SPLASH, OFFICIAL_SVG, OFFICIAL_BLACK_SVG,
        OFFICIAL_MARK, OFFICIAL_DARK_MARK, OFFICIAL_WHITE_MARK))
    and all(token in build for token in (
        "chatgpt_logo.png", "chatgpt_mark.png", "chatgpt_mark_black.png",
        "chatgpt_mark_white.png")))
add("splash_uses_official_mark",
    splash_image["official_white"]
    and not splash_image["unofficial_green"]
    and 0.98 <= splash_image["aspect"] <= 1.02)
add("launcher_uses_official_icon",
    launcher_image["official_white"]
    and launcher_image["official_black"]
    and not launcher_image["unofficial_green"]
    and 0.98 <= launcher_image["aspect"] <= 1.02)
add("notification_uses_official_mark",
    notify_image["official_white"]
    and 0.98 <= notify_image["aspect"] <= 1.02)
add("bubble_uses_official_mark",
    bubble_image["official_white"]
    and 0.98 <= bubble_image["aspect"] <= 1.02)
add("no_unofficial_green",
    not any(image["unofficial_green"] for image in (
        splash_image, launcher_image, notify_image, bubble_image)))
add("refresh_icon_resource",
    os.path.isfile(REFRESH_ICON)
    and "<vector" in read(REFRESH_ICON)
    and "ic_refresh.xml" in build)
add("no_template_identity",
    all(not any(token in text for token in (
            "Claude", "claude", "Bybit", "bybit", "TradingView", "tradingview",
            "chart", "Chart", "rewardful.com", "10A37F", "#D97757", "#F7A60F"))
        for text in (main, service, overlay_service, overlay_state, manifest, build,
                     colors, readme, verification_text)))

add("controls_visible_on_dark_background",
    "BRAND_COLOR = Color.rgb(19, 23, 34)" in main
    and "BRAND_COLOR = Color.rgb(19, 23, 34)" in overlay_service
    and "setTextColor(Color.WHITE)" in main
    and "#FFFFFFFF" in read(REFRESH_ICON)
    and "R.drawable.chatgpt_mark_white" in overlay_service)
add("verification_uses_real_package",
    "com.chatgpt.app" not in verification_text
    and "com\\.chatgpt\\.app" not in verification_text
    and verification_text.count("com.chatgpt.fast") >= 3)
add("verification_checks_real_snapshot_log",
    "snapshot applied for " in verification_text
    and "overlay snapshot applied" not in verification_text)

# Last-page restore and state ------------------------------------------------
add("state_saved",
    "protected void onSaveInstanceState" in main
    and "web.saveState(" in main)
add("state_restored",
    "savedInstanceState.getBundle(" in main
    and "web.restoreState(" in main
    and "STATE_KEY" in main)

state_branch = re.search(
    r'if \(webState != null\) \{([\s\S]*?)web\.restoreState\(webState\)', main)
state_pre = state_branch.group(1) if state_branch else ""
add("restore_path_sets_cache_first",
    "restoring = true" in state_pre and "applyRestoreCacheMode()" in state_pre)

catch_match = re.search(
    r'web\.restoreState\(webState\)[\s\S]*?\}\s*catch\s*\(Exception error\)\s*\{([\s\S]*?)\}',
    main)
catch_body = catch_match.group(1) if catch_match else ""
add("restore_fallback_preserves_restore",
    bool(catch_match)
    and "web.loadUrl(" in catch_body
    and "restoring = false" not in catch_body
    and "applyNormalCacheMode()" not in catch_body)

save_match = re.search(r'private void saveLastUrl\(String url\) \{([\s\S]*?)\n    \}', main)
save_body = save_match.group(1) if save_match else ""
add("last_url_persisted",
    "getSharedPreferences(PREFS" in main
    and "KEY_LAST_URL" in main
    and main.count("saveLastUrl(") >= 4)

auth_match = re.search(r'private static boolean isAuthUrl\(String url\) \{([\s\S]*?)\n    \}', main)
auth_body = auth_match.group(1) if auth_match else ""
add("auth_url_excluded",
    "return;" in save_body
    and "isAuthUrl(url)" in save_body
    and all(marker in auth_body for marker in (
        '"/signin"', '"/login"', '"/register"', '"accounts.google.com"')))
add("overlay_no_auth_save",
    all(marker in overlay_service for marker in (
        '"/signin"', '"/login"', '"/register"', '"accounts.google.com"'))
    and "isAuthUrl(url)" in body(overlay_service, "private void saveLastUrl(String url)"))

url_branch = re.search(
    r'\} else if \(lastUrl != null\) \{([\s\S]*?)\n        \} else \{', main)
url_body = url_branch.group(1) if url_branch else ""
page_finished = re.search(
    r'public void onPageFinished\(WebView view, String url\) \{([\s\S]*?)\n            \}', main)
page_finished_body = page_finished.group(1) if page_finished else ""
add("cache_scoped",
    all(token in main for token in (
        "LOAD_CACHE_ELSE_NETWORK", "LOAD_DEFAULT",
        "applyRestoreCacheMode", "applyNormalCacheMode"))
    and "applyRestoreCacheMode()" in url_body
    and url_body.find("applyRestoreCacheMode()") < url_body.find("web.loadUrl(lastUrl)")
    and "applyNormalCacheMode()" in page_finished_body)

capture = re.search(r'private void capturePageState\(\) \{([\s\S]*?)\n    \}', main)
capture_body = capture.group(1) if capture else ""
inject = re.search(r'private void injectSnapshot\(String url\) \{([\s\S]*?)\n    \}', main)
inject_body = inject.group(1) if inject else ""
pause = re.search(r'protected void onPause\(\) \{([\s\S]*?)\n    \}', main)
pause_body = pause.group(1) if pause else ""
restore_block = re.search(
    r'onPageFinished\(WebView view, String url\) \{[\s\S]*?if \(restoring\) \{([\s\S]*?)\n                \}',
    main)
restore_block_body = restore_block.group(1) if restore_block else ""
add("js_snapshot",
    all(token in main for token in (
        "evaluateJavascript", "JS_SNAPSHOT_KEY", "capturePageState", "injectSnapshot"))
    and "capturePageState()" in pause_body
    and "injectSnapshot(url)" in restore_block_body
    and "JS_SNAPSHOT_KEY +" in capture_body
    and "JS_SNAPSHOT_KEY +" in inject_body
    and "localStorage.removeItem(k)" in inject_body)

onCreate = re.search(r'protected void onCreate\([\s\S]*?\n    private void configureWebView', main)
create_body = onCreate.group(0) if onCreate else ""
add("no_spa_symbol_poll",
    not any(token in main or token in overlay_service for token in (
        "header-toolbar-symbol-search", "withSymbol(", '"/chart/"', '"?symbol="')))
add("restore_url_matched",
    "static boolean samePage" in main
    and "static String normalizeUrl" in main
    and "pageKey = lastUrl;" in create_body
    and "samePage(pageKey, url)" in restore_block_body
    and "private final Runnable restoreTimeout" in main
    and "restoreHandler.postDelayed(restoreTimeout" in main
    and "restoreHandler.removeCallbacks(restoreTimeout)" in restore_block_body
    and "restoreHandler.removeCallbacksAndMessages(null)" in main)
add("original_protections_intact",
    all(token in main for token in (
        "google-analytics.com", "CookieManager.getInstance().flush()", "navRepeat >= 6")))
add("no_unconditional_home",
    create_body.count("loadUrl(HOME)") == 1
    and bool(re.search(r'\}\s*else\s*\{\s*web\.loadUrl\(HOME\)', create_body)))

# Floating trigger and overlay shell ----------------------------------------
add("overlay_permission", "SYSTEM_ALERT_WINDOW" in manifest)
add("overlay_service_registered", 'android:name=".OverlayService"' in manifest)
add("overlay_state_class", "public static volatile boolean active" in overlay_state)
add("main_floating_trigger",
    "overlayButton" not in main
    and "floatingTrigger" in main
    and "MotionEvent.ACTION_MOVE" in main
    and "openOverlay()" in main
    and "Settings.ACTION_MANAGE_OVERLAY_PERMISSION" in main
    and "OverlayService.class" in main)
add("main_trigger_bottom_placement", "root.post(" in main and "root.getHeight()" in main)
add("overlay_main_guards", "if (OverlayState.active) {" in main
    and bool(re.search(r'if \(restoring\) \{\s*if \(!OverlayState\.active\) \{', main)))
add("overlay_existing_features_intact", all(token in main for token in (
    "chatgpt_fast_page_snapshot:", "doUpdateVisitedHistory", "LOAD_CACHE_ELSE_NETWORK")))
add("overlay_window_type",
    "TYPE_APPLICATION_OVERLAY" in overlay_service
    and "TYPE_PHONE" in overlay_service
    and "Build.VERSION.SDK_INT" in overlay_service)
add("overlay_window_controls", "updateViewLayout" in overlay_service
    and "MotionEvent.ACTION_MOVE" in overlay_service
    and "minimizeOverlay()" in overlay_service
    and "restoreOverlay()" in overlay_service
    and "closeOverlay()" in overlay_service)
add("overlay_foreground_notification", "startForeground" in overlay_service
    and "chatgpt_fast_overlay" in overlay_service
    and "PendingIntent" in overlay_service)
add("overlay_service_identity",
    'CHANNEL_ID = "chatgpt_fast_overlay"' in overlay_service
    and 'ACTION_CLOSE = "com.chatgpt.fast.CLOSE_OVERLAY"' in overlay_service
    and 'setContentTitle("ChatGPT")' in overlay_service)
add("live_webview_restore_preserved", "chatgpt_fast_page_snapshot:" in main
    and "KEY_LAST_URL" in main
    and "LOAD_CACHE_ELSE_NETWORK" in main
    and "injectSnapshot(url)" in main
    and "restoreTimeout" in main)
add("overlay_snapshot_triggers", "captureSnapshot()" in overlay_service
    and "CookieManager.getInstance().flush()" in overlay_service
    and "pollUrl" in overlay_service)
add("overlay_pip_flags",
    "FLAG_NOT_TOUCH_MODAL" in overlay_service
    and "FLAG_NOT_FOCUSABLE" in overlay_service
    and "FLAG_LAYOUT_IN_SCREEN" in overlay_service)
add("overlay_expand_full_screen",
    "expandToFullScreen()" in overlay_service
    and "MainActivity.class" in overlay_service)
add("overlay_expand_icon_only",
    '"Expand"' not in overlay_service
    and "ic_expand" in overlay_service
    and "ImageButton" in overlay_service)

add("overlay_chat_bubble",
    "chatBubble" in overlay_service
    and "GradientDrawable.OVAL" in overlay_service
    and "restoreOverlay()" in overlay_service
    and "minimizeOverlay()" in overlay_service)
add("overlay_bubble_tap_vs_drag",
    "bubbleMoved" in overlay_service
    and "!bubbleMoved" in overlay_service
    and "ACTION_CANCEL" in overlay_service)
add("overlay_handles_clear_of_bubble",
    "resizeHandles" in overlay_service
    and bool(re.search(r'private void minimizeOverlay\(\) \{[\s\S]*?setVisibility\(View\.GONE\)',
                       overlay_service))
    and bool(re.search(r'private void restoreOverlay\(\) \{[\s\S]*?setVisibility\(View\.VISIBLE\)',
                       overlay_service)))
add("overlay_small_bubble", "BUBBLE_DP = 28" in overlay_service)
button_bg = re.search(
    r'private GradientDrawable roundedButton\(\) \{([\s\S]*?)\n    \}', overlay_service)
button_bg_body = button_bg.group(1) if button_bg else ""
add("overlay_outline_on_window_only",
    "windowOutline()" in overlay_service
    and "windowBorder" in overlay_service
    and "setStroke(dp(BORDER_WIDTH_DP)" in overlay_service
    and "setStroke" not in button_bg_body)
add("overlay_controls_rounded",
    "roundedButton()" in overlay_service
    and overlay_service.count("setBackground(roundedButton())") >= 3)
add("overlay_drag_grip",
    'setContentDescription("Move overlay")' in overlay_service
    and "return dragWindow(event);" in overlay_service)
add("overlay_large_drag_zone",
    "GRIP_W_DP = 56" in overlay_service
    and "TITLE_H_DP = 52" in overlay_service
    and "dragZone.setOnTouchListener" in overlay_service
    and 'dragZone.setContentDescription("Move overlay")' in overlay_service)
drag_match = re.search(r'private boolean dragWindow\([\s\S]*?\n    \}', overlay_service)
drag_body = drag_match.group(0) if drag_match else ""
add("overlay_drag_consumes_up",
    "MotionEvent.ACTION_UP" in drag_body
    and "MotionEvent.ACTION_CANCEL" in drag_body
    and drag_body.rstrip().endswith("return true;\n    }"))
add("overlay_drag_slop",
    "DRAG_SLOP_DP = 4" in overlay_service
    and "dragMoved" in drag_body
    and "Math.abs(dx)" in drag_body
    and "Math.abs(dy)" in drag_body)
resize_match = re.search(r'private boolean resizeWindow\([\s\S]*?\n    \}', overlay_service)
resize_body = resize_match.group(0) if resize_match else ""
add("overlay_resize_consumes_up",
    "MotionEvent.ACTION_CANCEL" in resize_body
    and "ACTION_UP" in resize_body
    and "return true;" in resize_body)
add("overlay_responsive_chrome",
    "applyResponsiveChrome(" in overlay_service
    and "web.requestLayout()" in overlay_service)
add("overlay_reflow_viewport",
    "setUseWideViewPort(true)" in main
    and "setLoadWithOverviewMode(false)" in main
    and "meta[name=viewport]" in overlay_service
    and "width=device-width" in overlay_service)
fit_body_match = re.search(r'private void applyFitCss\([\s\S]*?\n    \}', overlay_service)
fit_body = fit_body_match.group(0) if fit_body_match else ""
add("overlay_fit_css",
    "CHATGPT_FIT_CSS" in overlay_service
    and "chatgpt-fast-fit-style" in overlay_service
    and "data-chatgptfast-fit" in overlay_service
    and "evaluateJavascript" in fit_body)
add("overlay_fit_modes",
    "FIT_COMPACT_DP = 120" in overlay_service
    and "FIT_FULL_DP = 240" in overlay_service
    and "applyFitCss(" in overlay_service)
add("overlay_fit_generic",
    not any(token in overlay_service for token in (
        "header-toolbar", "drawing-toolbar", "chart-toolbar",
        "dateRangeWrapper", "price-axis", "data-tvfast-fit", "tv-fast-fit-style")))
add("overlay_fit_no_reload",
    "web.reload()" not in fit_body and "web.loadUrl(" not in fit_body)
add("overlay_title_text_removed",
    'label.setText("ChatGPT Fast")' not in overlay_service
    and "titleLabel" not in overlay_service)
add("overlay_content_scales_with_size",
    "body.style.zoom" in fit_body
    and "FIT_FULL_DP" in fit_body
    and "Math.max(0.55f" in fit_body)
add("trigger_rounded_border", "circle.setStroke(" in main and "BORDER_COLOR" in main)
add("overlay_edge_resize",
    "HANDLE_" in overlay_service
    and "resizeWindow(event," in overlay_service
    and "Gravity.BOTTOM" in overlay_service
    and "Gravity.END" in overlay_service)
add("overlay_min_size_small", "MIN_SIZE_DP = 48" in overlay_service)

# Same-view overlay and underlay ---------------------------------------------
add("overlay_state_handoff",
    "handoffUrl" in overlay_state
    and "OverlayState.handoffUrl" in overlay_service
    and "OverlayState.handoffUrl" in main)
add("overlay_reuses_live_webview",
    "liveWebView" in overlay_state
    and "OverlayState.liveWebView" in main
    and "OverlayState.liveWebView" in overlay_service
    and "contentView.addView(web)" in overlay_service)
add("overlay_never_creates_or_loads_webview",
    "new WebView(" not in overlay_service
    and "web.loadUrl(" not in overlay_service)
open_body = body(main, "private void openOverlay()")
add("main_hands_live_webview_to_overlay",
    "OverlayState.liveWebView = web" in open_body
    and "removeView(web)" in open_body)
add("main_reattaches_returned_webview",
    "OverlayState.returningWebView" in main
    and "rootView.addView(web" in main)
add("returned_webview_stays_below_trigger",
    "rootView.addView(web, 0)" in main
    and "rootView.addView(web)" not in main)
add("overlay_restores_fullscreen_styling",
    "removeAttribute('data-chatgptfast-fit')" in overlay_service
    and "body.style.zoom=''" in overlay_service
    and "fullViewport" in overlay_service)
add("overlay_page_finish_hook",
    "pageFinishedListener" in overlay_state
    and "pageFinishedListener" in overlay_service
    and "pageFinishedListener" in main)
add("webview_not_destroyed_while_handed_off",
    "OverlayState.liveWebView != web" in main
    and "OverlayState.active" in main)
add("overlay_open_reveals_previous_task",
    "OverlayState.active = true" in open_body
    and "moveTaskToBack(true)" in open_body)

# Zero animations -------------------------------------------------------------
add("bubble_size_increased", "BUBBLE_DP = 28" in overlay_service)
add("overlay_window_animations_zero", "params.windowAnimations = 0" in overlay_service)
add("overlay_fullscreen_transition_zero",
    "FLAG_ACTIVITY_NO_ANIMATION" in overlay_service)
add("main_task_transition_zero", "overridePendingTransition(0, 0)" in main)
add("splash_animation_instant", "setDuration(0)" in main)
notification_body = body(overlay_service, "private void startForegroundNotification()")
add("overlay_notification_fullscreen_closes_overlay",
    'ACTION_EXPAND = "com.chatgpt.fast.EXPAND_OVERLAY"' in overlay_service
    and bool(re.search(
        r'ACTION_EXPAND\.equals\(intent\.getAction\(\)\)[\s\S]*?expandToFullScreen\(\)',
        overlay_service))
    and "expandIntent.setAction(ACTION_EXPAND)" in notification_body
    and "PendingIntent.getService(" in notification_body
    and "Intent full = new Intent(this, MainActivity.class)" not in notification_body)

# Manual refresh and official logo -------------------------------------------
main_refresh = body(main, "private void refreshPage()")
overlay_refresh = re.search(
    r"refreshButton\.setOnClickListener\([\s\S]*?\n        \}\);", overlay_service)
overlay_refresh_body = overlay_refresh.group(0) if overlay_refresh else ""
add("main_refresh_control",
    "refreshButton" in main
    and "addRefreshButton(" in main
    and 'setContentDescription("Refresh page")' in main
    and "DIAG manual refresh" in main
    and "web.reload()" in main_refresh)
add("overlay_refresh_control",
    "R.drawable.ic_refresh" in overlay_service
    and 'setContentDescription("Refresh page")' in overlay_service
    and "DIAG overlay manual refresh" in overlay_service
    and "web.reload()" in overlay_refresh_body)
add("splash_uses_official_logo",
    "R.drawable.chatgpt_logo" in main
    and "new ImageView(this)" in main
    and 'label.setText("ChatGPT Fast")' not in main)
add("overlay_uses_official_bubble",
    "R.drawable.chatgpt_mark_white" in overlay_service
    and "chatBubble.setImageResource" in overlay_service)
# Inspect only the error handler: a later, unrelated loadUrl (handoff sync) must
# not be mistaken for an automatic retry.
error_handler = re.search(r"public void onReceivedError\([\s\S]*?\n\s{12}\}", main)
error_handler_body = error_handler.group(0) if error_handler else ""
add("no_auto_retry",
    error_handler is not None
    and main.count("web.reload()") == 1
    and overlay_service.count("web.reload()") == 1
    and not re.search(r"web\.(reload|loadUrl)\(", error_handler_body))

# Fast startup ----------------------------------------------------------------
add("fast_splash_fallback",
    "SPLASH_FALLBACK_MS = 1200" in main
    and "}, SPLASH_FALLBACK_MS);" in main
    and "}, 6000);" not in main)
add("restore_timeout_unchanged",
    "restoreHandler.postDelayed(restoreTimeout, 6000)" in main)
add("splash_timing_log", 'Log.d(TAG, "DIAG hideSplash")' in main)

# Media upload / file chooser -------------------------------------------------
picker = read(FILE_PICKER)
add("file_picker_activity_source",
    "class FilePickerActivity extends Activity" in picker
    and "ValueCallback<Uri[]>" in picker
    and "onReceiveValue" in picker)
add("file_picker_manifest",
    'android:name=".FilePickerActivity"' in manifest
    and "Theme.Translucent.NoTitleBar" in manifest)
add("webview_chrome_client",
    "setWebChromeClient" in main and "onShowFileChooser" in main
    and "FilePickerActivity.pick" in main)
add("picker_accepts_media",
    'setType("*/*")' in picker
    and all(t in picker for t in ('"image/*"', '"video/*"', '"audio/*"')))
add("content_uri_access_enabled",
    "s.setAllowContentAccess(true)" in main
    and "s.setAllowContentAccess(false)" not in main)
add("file_access_enabled_for_uploads",
    "s.setAllowFileAccess(true)" in main
    and "s.setAllowFileAccess(false)" not in main)
add("selected_file_copied_to_cache",
    "copyToCache" in picker
    and "resolver.openInputStream(uri)" in picker
    and "Uri.fromFile(target)" in picker)
add("picker_multiple_and_permissions",
    "EXTRA_ALLOW_MULTIPLE" in picker
    and "FLAG_GRANT_READ_URI_PERMISSION" in picker
    and "ACTION_GET_CONTENT" in picker)
add("chooser_result_forwarded",
    "data.getClipData()" in picker and "data.getData()" in picker)

failed = 0
for name, ok in checks:
    print("Ruling: %s - %s" % ("PASS" if ok else "FAIL", name))
    if not ok:
        failed += 1
print("TOTAL: %d/%d passed" % (len(checks) - failed, len(checks)))
sys.exit(1 if failed else 0)
