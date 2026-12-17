#!/bin/bash
# Builds castlefire.apk and index.html (a copy to play in a computer's browser).
# Needs Ubuntu/Debian: sudo apt install default-jdk-headless aapt apksigner zipalign dalvik-exchange libandroid-23-java
set -euo pipefail
cd "$(dirname "$0")"
JAR=${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}
KEY=${KEYSTORE:-signing/castlefire.keystore}; PASS=${KEYSTORE_PASS:-castlefire}
rm -rf build; mkdir -p build/classes build/assets

python3 - <<'PY'
import base64
font = base64.b64encode(open('font/caveat-brush-latin-400-normal.woff2', 'rb').read()).decode()
page = open('app/game.html', encoding='utf-8').read().replace('__FONT__', font)
for out in ('index.html', 'build/assets/index.html'):
    open(out, 'w', encoding='utf-8').write(page)
PY

if [ ! -f "$KEY" ]; then   # made once; keep it private and keep it safe
  mkdir -p "$(dirname "$KEY")"
  keytool -genkeypair -keystore "$KEY" -storepass "$PASS" -keypass "$PASS" -alias castlefire \
    -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Castle Fire"
fi

javac --release 8 -Xlint:-options -classpath "$JAR" -d build/classes app/java/com/castlefire/*.java
dalvik-exchange --dex --output=build/classes.dex build/classes
aapt package -f -M app/AndroidManifest.xml -S app/res -A build/assets -I "$JAR" -F build/raw.apk
(cd build && aapt add raw.apk classes.dex >/dev/null)
zipalign -f 4 build/raw.apk build/aligned.apk
apksigner sign --ks "$KEY" --ks-pass "pass:$PASS" --min-sdk-version 22 --out castlefire.apk build/aligned.apk
rm -f castlefire.apk.idsig
echo "Built castlefire.apk"
