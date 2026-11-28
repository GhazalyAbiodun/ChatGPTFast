# Verification — ChatGPT Fast

Date: 2026-11-28

APK: `ChatGPTFast.apk`
SHA256: `62b93fb30a9199020cf4f5e4cfde165c04435640f4ef66eb36d7e8cc4937d770`

| Check | Result | Evidence |
| --- | --- | --- |
| Static guards | 105/105 passed | `python3 tests/check_sources.py` |
| Signed APK build | passed | `bash build.sh`; `apksigner verify --verbose` succeeded |
| Package identity | passed | `aapt2 dump badging`: `package: name='com.chatgpt.fast' versionCode='1' versionName='1.0'` |
| Visible label | passed | `aapt2 dump badging`: `application-label:'ChatGPT'` |
| Signing DN | passed | `apksigner verify --print-certs`: `CN=ChatGPT Fast, OU=Personal, O=Personal, L=NA, ST=NA, C=US` |
| Launcher resource | passed | `aapt2 dump badging`: `application-icon-160:'res/drawable-nodpi-v4/ic_launcher.png'` |
| Release hash | passed | `sha256sum ChatGPTFast.apk` equals `SHA256SUMS` and README |

Key observations:

- The APK loads the canonical URL `https://chatgpt.com/` in both the main activity and the
  overlay service.
- Official assets are packaged at their original aspect ratio: Play Store launcher icon,
  OpenAI-hosted white/black ChatGPT mark, and a notification icon derived from the official
  white mark.
- No Claude, Bybit, TradingView, chart, or unofficial green residue remains in source,
  manifest, build script, or verification scripts.
- Manual refresh is the only reload path; the error handler does not retry automatically.
- The overlay reuses the live WebView and never creates or loads a second WebView.

## Device verification

No ADB device was attached when this build was verified. `adb devices` reported an empty
device list, and `adb connect 127.0.0.1:42493` was refused. Therefore no on-device install,
launch, screenshot, or runtime log result is claimed here. The device scripts in
`verification/` are kept for use when a device is available.
