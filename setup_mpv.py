import urllib.request
import zipfile
import io
import os
import sys

# Automatically find your global Python Scripts directory
scripts_dir = os.path.join(os.path.dirname(sys.executable), "Scripts")

print(f"Downloading mpv.exe directly to {scripts_dir}...")

# Direct link to a stable Windows build of mpv
url = "https://github.com/shinchiro/mpv-winbuild-cmake/releases/download/20231210/mpv-x86_64-v3-20231210-git-901fb91.zip"

try:
    response = urllib.request.urlopen(url)
    print("Extracting...")
    with zipfile.ZipFile(io.BytesIO(response.read())) as z:
        # Extract only the mpv.exe file right where openhome expects it
        z.extract("mpv.exe", path=scripts_dir)
    print("\n✅ MPV installed successfully! Windows will now recognize it.")
    print("👉 You can now run: openhome call")
except Exception as e:
    print("\n❌ Error downloading:", e)
