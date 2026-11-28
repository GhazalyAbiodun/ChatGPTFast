# ChatGPT WebView wrapper design

## Goal

Publish a minimal Android WebView wrapper for the official ChatGPT web app, using the same
fast-start, last-page restore, same-WebView overlay, manual-refresh, and media-upload behavior
as the existing `Claude` and `BybitFast` wrappers.

## Binding decisions

- Project directory: `/data/data/com.termux/files/home/chatgpt-app`
- GitHub repository: `GhazalyAbiodun/ChatGPTFast`
- Package: `com.chatgpt.fast`
- Visible label: `ChatGPT`
- Home URL: `https://chatgpt.com/`
- APK: `ChatGPTFast.apk`
- Signing DN: `CN=ChatGPT Fast`
- Log tag: `ChatGPTFast`
- Preference namespace: `chatgpt_fast_state`
- WebView state key: `chatgpt_fast_webview`
- Snapshot key prefix: `chatgpt_fast_page_snapshot:`
- Keep-alive channel: `chatgpt_fast_keepalive`
- Overlay channel: `chatgpt_fast_overlay`
- Close-overlay action: `com.chatgpt.fast.CLOSE_OVERLAY`
- Version: `versionCode=1`, `versionName=1.0`; release tag/title `v1.0` / `ChatGPT v1.0`.

## Source pattern

Clone the latest generic wrapper behavior from `claude-app`, which already has:

- fast splash with 1.2 s fallback,
- saved WebView state and JS snapshot restore,
- last-URL restore with cache scoping,
- floating trigger and same-WebView overlay,
- overlay drag, resize, minimize, expand, and fit CSS,
- manual refresh in both full screen and overlay,
- `WebChromeClient.onShowFileChooser` and a transparent file-picker activity,
- automatic retry only through explicit user refresh, never in the error handler.

Adopt `bybit-app`'s release discipline: web-search official assets, add static guards for
identity and artwork, preserve existing releases, never clobber a published asset, and write
`SHA256SUMS` from the final signed APK.

## Authoritative sources

- Web app: `https://chatgpt.com/`
- Official Android listing: `https://play.google.com/store/apps/details?id=com.openai.chatgpt`
- Official Play icon URL used for the launcher:
  `https://play-lh.googleusercontent.com/T9J8e9oxxPd600j_KPM4KK2GHfNpUpGBdTy8lHPXBXpOUfGusRuZXj0UMgFNrP8we6LVt9V-AibEgcLootE6VK4=s0-br30`
- OpenAI-hosted white ChatGPT logo:
  `https://developers.openai.com/assets/siwc/sign-in-buttons/chatgpt-logo-white.svg`
- OpenAI-hosted black ChatGPT logo:
  `https://developers.openai.com/assets/siwc/sign-in-buttons/chatgpt-logo-black.svg`
- OpenAI brand guidance: `https://openai.com/brand/`

OpenAI's brand guidance says the ChatGPT and GPT brands are OpenAI trademarks, and says not
to stretch, crop, modify, mask, or use unapproved variations of wordmarks. The wrapper will
therefore use the downloaded official assets unchanged in aspect ratio. The icon from the
official Play listing is used only as the launcher icon. No unofficial `#10A37F` color is
introduced; the existing neutral wrapper chrome remains unchanged.

## Asset mapping

- `assets/ic_launcher.png`: official Play icon, 512×512 RGBA.
- `assets/chatgpt-logo-official.svg`: exact OpenAI-hosted white logo SVG.
- `assets/chatgpt-logo-black.svg`: exact OpenAI-hosted black logo SVG.
- `assets/chatgpt-mark-official.png`: rasterized white logo for splash and overlay bubble.
- `assets/chatgpt-mark-dark.png`: rasterized black logo for light backgrounds.
- `assets/ic_stat_notify.png`: monochrome-compatible white mark derived from the official logo.
- Build stages these as `chatgpt_logo`, `chatgpt_mark`, `chatgpt_mark_black`, and
  `chatgpt_mark_white` drawables.

## Behavior

No behavior changes from the generic wrapper template:

- WebView loads `https://chatgpt.com/` on first launch; returns to the last page otherwise.
- Login/cookies are handled by the device WebView; auth URLs are not persisted as last page.
- Splash hides on page finish or after 1.2 s.
- Refresh is manual only.
- Overlay moves the live WebView into an overlay window and returns it on expand/close; no
  reload or duplicate WebView.
- Uploads use the system content picker with image, video, audio, and document support.

## Verification

- Static guards run with `python3 tests/check_sources.py`.
- Build with `bash build.sh`, then verify the APK signature and label.
- If an ADB endpoint is available, install and launch the APK and capture logs/screenshots.
- Publish repo `ChatGPTFast` on `master`, then create release `v1.0` with
  `ChatGPTFast.apk` and `SHA256SUMS` and "What's new" notes. Never overwrite an existing
  release asset.

## Non-goals

- No official app reverse engineering or package signature replication.
- No Chrome custom tabs.
- No custom user-agent spoofing.
- No palette redesign.
- No use of OpenAI wordmark as the primary ChatGPT brand identifier.
