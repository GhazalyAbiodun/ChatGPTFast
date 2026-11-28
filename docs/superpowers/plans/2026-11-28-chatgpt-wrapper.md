# ChatGPT WebView wrapper implementation plan

Spec: `docs/superpowers/specs/2026-11-28-chatgpt-wrapper-design.md`.

Global constraints:

- Do not ask the user questions; the spec's binding decisions are authoritative.
- Use only authoritative OpenAI/ChatGPT assets already sourced in the spec.
- Write and run static guards before wrapper source files.
- No behavior changes from the generic wrapper template; only identity, branding, URL, and
  release naming change.
- Never overwrite or delete an existing GitHub release asset.
- Run the full static suite after every implementation step.

## Task 1: Bootstrap repository and failing static guards

1. Create the project directory if absent and initialize git with branch `master`.
   Expected: `git status --short` works in `/data/data/com.termux/files/home/chatgpt-app`.
2. Write `tests/check_sources.py` with guards for the final identity, build settings, official
   asset files, asset properties, fast startup, manual refresh, overlay behavior, uploads, and
   absence of Claude/Bybit residue. Include guards for exact values from the spec: package
   `com.chatgpt.fast`, label `ChatGPT`, URL `https://chatgpt.com/`, APK `ChatGPTFast.apk`,
   signing DN `CN=ChatGPT Fast`, log tag `ChatGPTFast`, channel and action IDs, drawable names,
   and `SPLASH_FALLBACK_MS = 1200`.
   Expected: the file exists and contains at least 100 `add(` guard registrations.
3. Run `python3 tests/check_sources.py`.
   Expected: command exits 1 and prints `TOTAL: 0/N passed` or another clearly red result
   because no wrapper source/assets exist yet. Save the output to
   `.superpowers/sdd/2026-11-28-chatgpt-wrapper/task1-red.txt`.
4. Commit only the spec, plan, and failing guard file.
   Expected: `git log -1 --oneline` names the bootstrap commit.

## Task 2: Implement wrapper identity, assets, and build

1. From `claude-app`, copy only the generic source/config files needed for the wrapper:
   `AndroidManifest.xml`, `build.sh`, `.gitignore`, `res/drawable/*.xml`, `res/values/*.xml`,
   `src/com/claude/app/*.java`, and `verification/*.py`. Rename Java source path to
   `src/com/chatgpt/fast/`.
   Expected: all five Java classes exist under `src/com/chatgpt/fast/`.
2. Rename every Claude-specific identifier and string to the ChatGPT identity from the spec:
   package imports, class package declarations, `HOME`, `TAG`, preference keys, state keys,
   snapshot keys, channels, close action, build output, generated `R.java` path, signing DN,
   notification text, comments, log messages, fit CSS data attributes, and resource names.
   Replace chart/Claude-specific wording with neutral ChatGPT wording. Keep the home URL
   exactly `https://chatgpt.com/` in both `MainActivity` and `OverlayService`.
   Expected: no `claude`, `bybit`, `chart`, `trading`, `rewardful.com`, or `accounts.google.com`
   residue remains in wrapper source, manifest, build script, or colors file, except the
   existing auth URL exclusions where those are intentional (retain `signin`, `login`,
   `register`, and `accounts.google.com` only in auth-exclusion helpers).
3. Convert the official OpenAI-hosted ChatGPT logo SVGs to PNG using the locally installed
   `sharp` rasterizer. Preserve aspect ratio; do not crop, stretch, recolor, or modify paths.
   Copy the official Play icon unchanged to `assets/ic_launcher.png`. Copy the exact SVG files
   into `assets/`. Create `assets/chatgpt-mark-official.png` and
   `assets/chatgpt-mark-dark.png` from the official SVGs, plus
   `assets/ic_stat_notify.png` from the white mark.
   Expected: all declared asset paths exist; launcher is 512×512 RGBA; rasterized marks are
   square and non-empty.
4. Update `build.sh` to stage `chatgpt_logo.png`, `chatgpt_mark.png`, `chatgpt_mark_black.png`,
   and `chatgpt_mark_white.png` into `build/res/drawable-nodpi/`, and compile
   `com/chatgpt/fast/R.java`.
   Expected: build script contains exact staged filenames and package path.
5. Run `python3 tests/check_sources.py`.
   Expected: command exits 0 and prints `TOTAL: N/N passed`; save output to
   `.superpowers/sdd/2026-11-28-chatgpt-wrapper/task2-final.txt`.
6. Commit the implementation.
   Expected: `git status --short` is clean except ignored build output.

## Task 3: Build and verify the signed APK

1. Run `bash build.sh`.
   Expected: `ChatGPTFast.apk` is produced and `apksigner verify --verbose` succeeds inside
   the build script.
2. Run `python3 tests/check_sources.py` again.
   Expected: `TOTAL: N/N passed`.
3. Inspect the APK label and signing certificate with `aapt dump badging` and `apksigner
   verify --print-certs`.
   Expected: label `ChatGPT`, package `com.chatgpt.fast`, signer DN contains `CN=ChatGPT Fast`.
4. Compute `sha256sum ChatGPTFast.apk` and write `README.md` and `SHA256SUMS` with that exact
   final hash. The README must mention the download URL, package, label, manual refresh,
   official assets, and static guard command.
   Expected: hash in README equals hash in `SHA256SUMS` equals actual APK hash.
5. If ADB is available, install with `adb install -r ChatGPTFast.apk`, launch the app, and
   capture `logcat` plus a screenshot. If no device is available, record that in
   `verification/RESULTS.md` as an explicit limitation.
   Expected: verification artifact exists and does not claim device success without evidence.
6. Commit verification updates and the final APK/hash files.
   Expected: working tree clean.

## Task 4: Publish repository and release

1. Verify `GhazalyAbiodun/ChatGPTFast` does not already exist; if it does, inspect it and do
   not overwrite any release asset.
   Expected: existence decision recorded in the ledger.
2. Create the GitHub repository if absent and add `origin`.
   Expected: `git remote get-url origin` points to `https://github.com/GhazalyAbiodun/ChatGPTFast.git`.
3. Push `master`.
   Expected: remote `refs/heads/master` equals local `HEAD`.
4. Create release `v1.0` with title `ChatGPT v1.0`, notes beginning `What's new`, and assets
   `ChatGPTFast.apk` plus `SHA256SUMS`.
   Expected: `gh release view v1.0` shows both assets and the notes.
5. Download the release assets to a temporary directory and compare SHA256 digests with the
   local files.
   Expected: all digests match; no existing release asset was deleted or replaced.
6. Record final URLs, hashes, and commit in the ledger.
   Expected: ledger contains a `Task 4: complete` line with evidence.

## Final review

Review the whole branch against the spec, paying particular attention to: identity residue,
home URL correctness, official asset provenance, no automatic retry, no duplicate WebView in
overlay, upload chooser wiring, correct signing DN, and release asset preservation.
