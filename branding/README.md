# iCloud Sync branding

This fork is upstream Skykeep (GPL-3.0, Yashwanth Kamireddi) with a new
name and new icons, and its own update channel. It is not affiliated with
Apple Inc., and it is not the official Skykeep app.

## What changes, and what does not

**Changes — display only:**
- App name: `Skykeep` → `iCloud Sync` (Windows product name and window
  title, Android `app_name`, Start-menu / desktop entries:
  iCloud Notes, iCloud Reminders, iCloud Calendar, iCloud Contacts,
  iCloud Drive, iCloud Photos, Send to iPhone (iCloud Sync))
- Icons: the main icon (blue sync glyph) and the six service icons
  (Notes, Reminders, Calendar, Contacts, Drive, Photos), in
  `branding/icons/*.png` (1024px masters) with base64 copies beside them
  (`*.png.b64`). `branding/apply-branding.py` regenerates every derived
  size from those masters, including the tray, notification and launcher
  icons and the main app's mark.
- Windows updater: endpoint repointed to this fork's
  `releases/latest/download/latest.json`, public key replaced with this
  fork's own Tauri signing key.

**Does not change:**
- Package / bundle identifiers: `io.github.yashwanthkamireddi.Skykeep`
  (desktop) and `io.github.yashwanthkamireddi.skykeep` (Android).
  Changing those would break updates, the Android account, and sync.
- The sync engine, sign-in, and all app logic.
- The Android account type and sync authorities, which come from the
  applicationId.

## How branding survives upstream syncs

`branding/apply-branding.py` regenerates every derived icon size and
re-applies the rename from the masters in `branding/icons/`. The daily
sync workflow (`.github/workflows/sync-upstream.yml`) merges upstream
main, then runs this script, so an upstream icon change or version bump
never leaves the fork with the old Skykeep look.

## Update channel

- **Windows:** the built-in Tauri updater, pointed at this fork's
  releases. Install once from the NSIS `.exe` installer; afterwards an
  update is offered in the app, downloads only when asked, is verified
  against this fork's public key, and installs on restart.
- **Android:** no in-app updater in Skykeep. Point Obtainium at this
  fork's releases; it notifies, downloads the APK, and asks to install.
  Every APK is signed with the same Android key, so it updates over the
  previous iCloud Sync APK (not over the official Skykeep APK — that
  needs an uninstall first, then a fresh sign-in; iCloud data re-syncs).

## Secrets (never committed)

The fork's GitHub Secrets, set by the owner in the fork's Settings:
- `ANDROID_KEYSTORE` (base64 of the PKCS12 keystore, alias `skykeep`)
  and `ANDROID_KEYSTORE_PASSWORD`
- `TAURI_SIGNING_PRIVATE_KEY` and `TAURI_SIGNING_PRIVATE_KEY_PASSWORD`
  (empty password in this fork's first key)

Lose the Android keystore and no future APK can update over the
installed one — only an uninstall and fresh install will work.
