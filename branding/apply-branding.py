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
    # The main app's own mark, as Mark.tsx shows it: 100px at 1x, with the
    # 2x/3x densities upstream added in v0.5.0. The old "Sk" mark is gone;
    # rename() below updates the imports.
    save_png(main, ROOT / "src/assets/icloud-sync-mark.png", 100)
    save_png(main, ROOT / "src/assets/icloud-sync-mark@2x.png", 200)
    save_png(main, ROOT / "src/assets/icloud-sync-mark@3x.png", 300)
    for old_mark in ["skykeep-mark.png", "skykeep-mark@2x.png", "skykeep-mark@3x.png"]:
        old = ROOT / "src/assets" / old_mark
        if old.exists():
            old.unlink()
    # No upstream monochrome glyph on the main launcher icon: themed icons
    # show iCloud Sync's own icon in colour (ic_launcher.xml has no
    # monochrome layer in the fork).
    for folder in ["mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"]:
        mono = ROOT / f"android/app/src/main/res/mipmap-{folder}/ic_launcher_monochrome.png"
        if mono.exists():
            mono.unlink()
    # Upstream's icon masters and the README's icons are iCloud Sync's too:
    # no Skykeep artwork anywhere in the fork.
    save_png(main, ROOT / "packaging/icons/masters/logo.png", 1024)
    save_png(main, ROOT / "packaging/icons/masters/logo-bare.png", 1024)
    save_png(main, ROOT / "packaging/icons/masters/send.png", 1024)
    save_png(main, ROOT / "docs/media/icons/logo.png", 192)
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
        save_png(im, ROOT / f"packaging/icons/masters/{name}.png", 1024)
        save_png(im, ROOT / f"docs/media/icons/{name}.png", 128)
        for s in [16, 24, 32, 48, 64, 128, 256, 512]:
            save_png(im, ROOT / f"packaging/icons/apps/hicolor/{s}x{s}/apps/io.github.yashwanthkamireddi.Skykeep.{cap}.png", s)
    # Android home/onboarding/sign-in artwork (drawable-nodpi): the home rows
    # use app_<service>.png, onboarding/sign-in/About use skykeep_logo.png,
    # the share screen uses app_send.png.
    save_png(main, ROOT / "android/app/src/main/res/drawable-nodpi/skykeep_logo.png", 288)
    for name in apps:
        save_png(load(name), ROOT / f"android/app/src/main/res/drawable-nodpi/app_{name}.png", 192)
    save_png(main, ROOT / "android/app/src/main/res/drawable-nodpi/app_send.png", 192)
    # Per-service launcher foregrounds, replicating android/app/icons/make.py
    # (ImageMagick -trim, then -resize WxW to fit, centred on a transparent
    # square) in PIL, so CI needs no ImageMagick for these.
    for name in ["notes", "reminders", "photos", "drive"]:
        im = load(name)
        bbox = im.getchannel("A").getbbox()
        trimmed = im.crop(bbox) if bbox else im
        for folder, scale in [("mdpi", 1), ("hdpi", 1.5), ("xhdpi", 2), ("xxhdpi", 3), ("xxxhdpi", 4)]:
            side = round(108 * scale)
            width = round(side * 242 / 432)
            # Fit inside width x width, keeping aspect (plain resize: PIL's
            # thumbnail() would pre-reduce and shift pixels vs -resize).
            tw, th = trimmed.size
            s = min(width / tw, width / th)
            fitted = trimmed.resize((max(1, round(tw * s)), max(1, round(th * s))), Image.LANCZOS)
            canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
            # Plain paste (no mask): -extent only extends the canvas, it
            # does not re-blend the artwork. Pasting with the image as its
            # own mask would darken and double-apply the edge alpha.
            canvas.paste(fitted, ((side - fitted.width) // 2, (side - fitted.height) // 2))
            canvas.save(ROOT / f"android/app/src/main/res/mipmap-{folder}/ic_launcher_{name}_foreground.png")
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

    # Android strings: every user-visible "Skykeep" becomes "iCloud Sync".
    # Keys are lowercase (skykeep) and the case-sensitive replace leaves them
    # alone; app_name is already "iCloud Sync" above.
    for p in sorted((ROOT / "android/app/src/main/res").glob("values*/strings.xml")):
        t = p.read_text(encoding="utf-8")
        t = t.replace("Skykeep", "iCloud Sync")
        p.write_text(t, encoding="utf-8")

    # Android hardcoded user-visible literals: the About title, the report
    # filename, and the problem-report labels. ReportPage.kt's fact("Skykeep")
    # lookup follows the renamed facts key, so the version still reaches the
    # issue URL.
    # About lives in ui/account/About.kt since upstream's Android rebuild:
    # its title and its source-code link are the fork's.
    about_kt = ROOT / "android/app/src/main/kotlin/io/github/yashwanthkamireddi/skykeep/ui/account/About.kt"
    t = about_kt.read_text(encoding="utf-8")
    t = t.replace('Text("Skykeep${version', 'Text("iCloud Sync${version')
    t = t.replace('Uri.parse("https://github.com/YashwanthKamireddi/Skykeep")',
                  'Uri.parse("https://github.com/bstawy/iCloud-Sync")')
    about_kt.write_text(t, encoding="utf-8")

    report = ROOT / "android/app/src/main/kotlin/io/github/yashwanthkamireddi/skykeep/ui/ReportPage.kt"
    t = report.read_text(encoding="utf-8")
    t = t.replace('val name = "Skykeep report "', 'val name = "iCloud Sync report "')
    t = t.replace('fact("Skykeep")', 'fact("iCloud Sync")')
    report.write_text(t, encoding="utf-8")

    prob = ROOT / "android/app/src/main/kotlin/io/github/yashwanthkamireddi/skykeep/ui/ProblemReport.kt"
    t = prob.read_text(encoding="utf-8")
    t = t.replace('"Skykeep" to "', '"iCloud Sync" to "')
    t = t.replace('append("Skykeep ended: ', 'append("iCloud Sync ended: ')
    t = t.replace('"Skykeep problem report\\nPart of Skykeep: ',
                  '"iCloud Sync problem report\\nPart of iCloud Sync: ')
    t = t.replace('"Skykeep diagnostic report\\n"', '"iCloud Sync diagnostic report\\n"')
    prob.write_text(t, encoding="utf-8")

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
    t = (t.replace('import icon from "../assets/skykeep-mark.png";',
                   'import icon from "../assets/icloud-sync-mark.png";')
          .replace('import icon2x from "../assets/skykeep-mark@2x.png";',
                   'import icon2x from "../assets/icloud-sync-mark@2x.png";')
          .replace('import icon3x from "../assets/skykeep-mark@3x.png";',
                   'import icon3x from "../assets/icloud-sync-mark@3x.png";'))
    mark.write_text(t, encoding="utf-8")
    print("rename: ok")


if __name__ == "__main__":
    icons()
    rename()
