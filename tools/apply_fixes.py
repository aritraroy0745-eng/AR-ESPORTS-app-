"""Runs before the APK build. Applies small, design-neutral bug fixes to
app/src/main/assets/index.html. Safe to run many times."""
import pathlib, sys

p = pathlib.Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

if "PUT_YOUR_HTML_HERE" in s or len(s) < 5000:
    print("ERROR: app/src/main/assets/index.html is still the placeholder.")
    print("Paste your full app HTML into that file, commit, and push again.")
    sys.exit(1)

FIXES = [
    # 1) Banner race: root /banners could be wiped by app_settings listener
    ("banner-race-a",
     "renderBannersFromSource(d.banners);",
     "renderBannersFromSource((d.banners&&typeof d.banners=='object'&&Object.keys(d.banners).length>0)?d.banners:(window.__rootBanners||null));",
     "window.__rootBanners"),
    ("banner-race-b",
     "const rootBanners=s.val();",
     "const rootBanners=s.val();window.__rootBanners=rootBanners;",
     "window.__rootBanners=rootBanners"),
    # 2) Referral link must not point to the in-app address
    ("referral-link",
     "function buildReferralShareLink(code){",
     "function buildReferralShareLink(code){if(/appassets\\.androidplatform\\.net$/.test(window.location.hostname)){const _s=cachedAppSettings||{};return pickNonEmpty(_s.refer_base_url,_s.referral_base_url,_s.app_url,_s.update_link,_s.apk_url)||'';}",
     "appassets\\.androidplatform"),
]

for name, old, new, marker in FIXES:
    if marker in s:
        print(f"[skip] {name}: already applied")
    elif s.count(old) == 1:
        s = s.replace(old, new)
        print(f"[ok]   {name}")
    else:
        print(f"[warn] {name}: pattern found {s.count(old)} times, not changed")

p.write_text(s, encoding="utf-8")
