# ChatGPT

A minimal Android WebView wrapper for the official [ChatGPT](https://chatgpt.com/) web app,
with a floating, resizable overlay and manual refresh.

## Download

**[Download ChatGPTFast.apk](https://github.com/GhazalyAbiodun/ChatGPTFast/releases/latest/download/ChatGPTFast.apk)**

Signed APK, SHA256:

```
62b93fb30a9199020cf4f5e4cfde165c04435640f4ef66eb36d7e8cc4937d770
```

The same hash is recorded in `SHA256SUMS`.

## Install

1. Download `ChatGPTFast.apk` onto your Android device (Android 5.0 / API 21 or newer).
2. Open the file and allow installation from unknown apps when prompted.
3. Open **ChatGPT** and sign in with your OpenAI account in the WebView. Cookies are kept by
   the device WebView across launches.
4. Tap the refresh icon in the app or in the overlay title bar if a page fails to load.

The floating chat button opens a same-page overlay: it reuses the live WebView, so no page is
reloaded when opening, expanding, dragging, or resizing it. Grant the "display over other
apps" permission on first use if your device requires it.

> Note: `chatgpt.com` requires network access and an account for normal use. When a page
> fails, the app shows the error quickly; use the refresh button to retry manually. The app
> never retries automatically.

## Features

- Package `com.chatgpt.fast`, label **ChatGPT**, log tag `ChatGPTFast`.
- Last page restored on launch without an automatic reload.
- Manual refresh controls in full screen and in the overlay, operating on the live WebView.
- Floating overlay with underlay, drag, resize, responsive fit, minimize bubble, and expand.
- File, image, video, and audio uploads through the system content picker.
- Official ChatGPT/OpenAI artwork: launcher icon from the official Google Play listing and
  ChatGPT mark from OpenAI's own sign-in assets. ChatGPT and OpenAI trademarks belong to
  OpenAI.
- Fast startup: splash fallback is 1.2 s so a stalled network request does not hold the app.

## Brand assets

The wrapper uses only assets sourced from authoritative OpenAI pages:

- Web app: `https://chatgpt.com/`
- Google Play listing: `https://play.google.com/store/apps/details?id=com.openai.chatgpt`
- Official Play icon: `play-lh.googleusercontent.com/...=s0-br30`
- OpenAI-hosted ChatGPT logos: `developers.openai.com/assets/siwc/sign-in-buttons/`

The artwork is copied or rasterized at its original aspect ratio; it is not stretched,
cropped, recoloured, or modified. No unofficial ChatGPT green is used.

## Build

Built in Termux with tools already available there (`aapt2`, `javac`, `dx`, `keytool`,
`apksigner`, `zip`). `android.jar` is expected at `~/popup/android.jar` or
`./toolchain/android.jar`.

```sh
bash build.sh
```

`build.sh` generates `signing/debug.keystore` on first run if it is missing; it is a local,
self-signed debug key, not a publishing key.

## Verification

```sh
python3 tests/check_sources.py          # static guards: 105/105
bash build.sh                           # signed APK build and apksigner verification
```

Fresh results are in `verification/RESULTS.md`.
