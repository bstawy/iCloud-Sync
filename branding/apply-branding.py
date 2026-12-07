#!/usr/bin/env python3
"""iCloud Sync branding: re-apply icons + rename on top of upstream Skykeep.

Run from the repository root after a sync from upstream, or on a fresh
checkout:  python3 branding/apply-branding.py

It only touches display assets and display names. It never touches:
- the sync engine (crates/*, src-tauri/src/* except the Send-To entry name)
- the package / bundle identifiers (io.github.yashwanthkamireddi.Skykeep,
  io.github.yashwanthkamireddi.skykeep on Android)
- the account type / sync authorities (derived from the Android applicationId)

So an update keeps working exactly like upstream, with new icons and the
iCloud Sync name. The public key for the Windows updater is left as it is
in src-tauri/tauri.conf.json (set once when the fork was created); pass
ICLOUD_SYNC_PUBKEY to set it explicitly.
"""
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS = ROOT / "branding" / "icons"

# Masters are stored as .b64 text in git (GitHub's file API is text-only),
# decoded here on first use. If the PNGs are already present, this is a no-op.
import base64 as _b64
for _b in sorted(ICONS.glob("*.png.b64")):
    _png = _b.with_suffix("")
    if not _png.exists():
        _png.write_bytes(_b64.b64decode(_b.read_text(encoding="utf-8")))

from PIL import Image


def load(name):
    return Image.open(ICONS / f"{name}-1024.png").convert("RGBA")


def save_png(im, path, size):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.resize((size, size), Image.LANCZOS).save(path)


def save_ico(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    im.save(path, format="ICO", sizes=sizes)


def icons():
    main = load("main")
    for s in [16, 24, 32, 48, 64, 128]:
        save_png(main, ROOT / f"src-tauri/icons/{s}x{s}.png", s)
    save_png(main, ROOT / "src-tauri/icons/128x128@2x.png", 256)
    save_png(main, ROOT / "src-tauri/icons/icon.png", 512)
    save_ico(main, ROOT / "src-tauri/icons/icon.ico")
    # Tray (Windows/Linux): the sizes main.rs embeds, plus the 64px tray.png.
    for s in [16, 22, 24, 32, 48, 64]:
        save_png(main, ROOT / f"src-tauri/icons/tray-{s}.png", s)
    save_png(main, ROOT / "src-tauri/icons/tray.png", 64)
    # Notification icons, as the alert code embeds them (256px).
    save_png(main, ROOT / "src-tauri/icons/notify.png", 256)
    save_png(main, ROOT / "src-tauri/icons/notify-send.png", 256)
    # The main app's own mark, as Mark.tsx shows it (512px). The old
    # "Sk" mark is gone; rename() below updates the import.
    save_png(main, ROOT / "src/assets/icloud-sync-mark.png", 512)
    old_mark = ROOT / "src/assets/skykeep-mark.png"
    if old_mark.exists():
        old_mark.unlink()
    save_png(main, ROOT / "packaging/icons/skykeep-1024.png", 1024)
    for s, folder in [(108, "mdpi"), (162, "hdpi"), (216, "xhdpi"), (324, "xxhdpi"), (432, "xxxhdpi")]:
        canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        inner = int(s * 0.82)
        resized = main.resize((inner, inner), Image.LANCZOS)
        canvas.paste(resized, ((s - inner) // 2, (s - inner) // 2), resized)
        canvas.save(ROOT / f"android/app/src/main/res/mipmap-{folder}/ic_launcher_foreground.png")
    apps = {"notes": "Notes", "reminders": "Reminders", "calendar": "Calendar",
            "contacts": "Contacts", "drive": "Drive", "photos": "Photos"}
    for name, cap in apps.items():
        im = load(name)
        save_png(im, ROOT / f"packaging/icons/apps/{name}-1024.png", 1024)
        save_png(im, ROOT / f"packaging/icons/apps/{name}-256.png", 256)
        save_ico(im, ROOT / f"packaging/icons/apps/{name}.ico")
        # Notification icon for this service's alerts (256px).
        save_png(im, ROOT / f"src-tauri/icons/notify-{name}.png", 256)
        # Launcher tile inside the main app's window (256px, Launcher.tsx).
        save_png(im, ROOT / f"src/assets/apps/{name}.png", 256)
        for s in [16, 24, 32, 48, 64, 128, 256, 512]:
            save_png(im, ROOT / f"packaging/icons/apps/hicolor/{s}x{s}/apps/io.github.yashwanthkamireddi.Skykeep.{cap}.png", s)
    print("icons: ok")


def rename():
    conf_path = ROOT / "src-tauri/tauri.conf.json"
    conf = json.loads(conf_path.read_text(encoding="utf-8"))
    conf["productName"] = "iCloud Sync"
    conf["app"]["windows"][0]["title"] = "iCloud Sync"
    conf["bundle"]["homepage"] = "https://github.com/bstawy/iCloud-Sync"
    conf["plugins"]["updater"]["endpoints"] = [
        "https://github.com/bstawy/iCloud-Sync/releases/latest/download/latest.json"
    ]
    pubkey = os.environ.get("ICLOUD_SYNC_PUBKEY", "").strip()
    if pubkey:
        conf["plugins"]["updater"]["pubkey"] = pubkey
    conf_path.write_text(json.dumps(conf, indent=2) + "\n", encoding="utf-8")

    p = ROOT / "android/app/src/main/res/values/strings.xml"
    t = p.read_text(encoding="utf-8")
    t = t.replace('<string name="app_name" translatable="false">Skykeep</string>',
                  '<string name="app_name" translatable="false">iCloud Sync</string>')
    p.write_text(t, encoding="utf-8")

    for f in (ROOT / "packaging/apps").glob("*.desktop"):
        txt = f.read_text(encoding="utf-8")
        txt = (txt.replace("Skykeep Notes", "iCloud Notes")
                  .replace("Skykeep Reminders", "iCloud Reminders")
                  .replace("Skykeep Calendar", "iCloud Calendar")
                  .replace("Skykeep Contacts", "iCloud Contacts")
                  .replace("Skykeep Drive", "iCloud Drive")
                  .replace("Skykeep Photos", "iCloud Photos")
                  .replace("Skykeep Send to iPhone", "iCloud Send to iPhone"))
        txt = re.sub(r"^(Name=)Skykeep$", r"\1iCloud Sync", txt, flags=re.M)
        f.write_text(txt, encoding="utf-8")

    wxs = ROOT / "packaging/windows/app-shortcuts.wxs"
    t = wxs.read_text(encoding="utf-8")
    for a, b in [("Skykeep Notes", "iCloud Notes"), ("Skykeep Reminders", "iCloud Reminders"),
                 ("Skykeep Calendar", "iCloud Calendar"), ("Skykeep Contacts", "iCloud Contacts"),
                 ("Skykeep Drive", "iCloud Drive"), ("Skykeep Photos", "iCloud Photos")]:
        t = t.replace(f'Name="{a}"', f'Name="{b}"')
    t = t.replace("iPhone (Skykeep).lnk", "iPhone (iCloud Sync).lnk")
    wxs.write_text(t, encoding="utf-8")

    nsh = ROOT / "packaging/windows/installer-hooks.nsh"
    t = nsh.read_text(encoding="utf-8").replace("iPhone (Skykeep).lnk", "iPhone (iCloud Sync).lnk")
    nsh.write_text(t, encoding="utf-8")

    send = ROOT / "src-tauri/src/send.rs"
    t = send.read_text(encoding="utf-8")
    t = t.replace('const SEND_TO_ENTRY: &str = "iPhone (Skykeep).lnk";',
                  'const SEND_TO_ENTRY: &str = "iPhone (iCloud Sync).lnk";')
    send.write_text(t, encoding="utf-8")

    mark = ROOT / "src/components/Mark.tsx"
    t = mark.read_text(encoding="utf-8")
    t = t.replace('import icon from "../assets/skykeep-mark.png";',
                  'import icon from "../assets/icloud-sync-mark.png";')
    mark.write_text(t, encoding="utf-8")
    print("rename: ok")


if __name__ == "__main__":
    icons()
    rename()
