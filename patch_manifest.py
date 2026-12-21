import os, re, shutil
from PIL import Image

mpath = "android/app/src/main/AndroidManifest.xml"
with open(mpath, "r", encoding="utf-8") as f:
    xml = f.read()

for perm in ["android.permission.INTERNET", "android.permission.ACCESS_NETWORK_STATE"]:
    if perm not in xml:
        xml = xml.replace("<application", f'<uses-permission android:name="{perm}" />\n    <application', 1)

app_id = "ca-app-pub-2265055920929121~5593044236"
if "com.google.android.gms.ads.APPLICATION_ID" not in xml:
    meta = (
        '\n        <meta-data\n'
        '            android:name="com.google.android.gms.ads.APPLICATION_ID"\n'
        f'            android:value="{app_id}" />\n    '
    )
    xml = xml.replace("</application>", meta + "</application>", 1)

if "android:screenOrientation" not in xml:
    xml = re.sub(
        r'(<activity[^>]*MainActivity[^>]*)(>)',
        r'\1 android:screenOrientation="sensorLandscape"\2',
        xml,
        count=1,
    )

with open(mpath, "w", encoding="utf-8") as f:
    f.write(xml)
print("AndroidManifest.xml patched!")

gpath = "android/app/build.gradle"
with open(gpath, "r", encoding="utf-8") as f:
    gradle = f.read()
gradle = re.sub(r"versionCode\s+\d+", "versionCode 2", gradle, count=1)
gradle = re.sub(r'versionName\s+"[^"]+"', 'versionName "2.0"', gradle, count=1)
with open(gpath, "w", encoding="utf-8") as f:
    f.write(gradle)
print("build.gradle bumped to versionCode 2 / versionName 2.0!")

if os.path.exists("icon.png"):
    icon = Image.open("icon.png").convert("RGBA")
    res_dir = "android/app/src/main/res"
    # Remove default adaptive XML overrides so Android 8-15 always displays Sheru icon.png
    anydpi = os.path.join(res_dir, "mipmap-anydpi-v26")
    if os.path.isdir(anydpi):
        shutil.rmtree(anydpi)
    sizes = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }
    for folder, px in sizes.items():
        d = os.path.join(res_dir, folder)
        if os.path.isdir(d):
            resized = icon.resize((px, px), Image.LANCZOS)
            resized.save(os.path.join(d, "ic_launcher.png"), "PNG")
            resized.save(os.path.join(d, "ic_launcher_round.png"), "PNG")
            fg_px = int(round(px * 2.25))
            fg = Image.new("RGBA", (fg_px, fg_px), (0, 0, 0, 0))
            inner = int(round(fg_px * 0.78))
            ic_s = icon.resize((inner, inner), Image.LANCZOS)
            fg.paste(ic_s, ((fg_px - inner) // 2, (fg_px - inner) // 2), ic_s)
            fg.save(os.path.join(d, "ic_launcher_foreground.png"), "PNG")
    print("All Android mipmap launcher icons replaced with Sheru icon.png!")
