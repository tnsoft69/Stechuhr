#!/usr/bin/env bash
# Baut Stechuhr-<Version>.apk ohne Android Studio/Gradle.
# Benötigt (Ubuntu/Debian): sudo apt install openjdk-17-jdk aapt dalvik-exchange zipalign apksigner android-sdk-platform-23 python3
# Aufruf:  ./build.sh [pfad/zur/web/index.html]   (Standard: ../index.html)
set -euo pipefail
cd "$(dirname "$0")"
WEB_SRC="${1:-../index.html}"
ANDROID_JAR="${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}"
KS=keystore/stechuhr-release.jks
OUT=out
rm -rf "$OUT"; mkdir -p "$OUT/classes" "$OUT/gen"

echo "1/6 Web-App übernehmen";  python3 tools/prepare_web.py "$WEB_SRC" assets/www/index.html
VER=$(grep -oP "APP_VERSION='\K[0-9]+\.[0-9]+\.[0-9]+" assets/www/index.html || echo 1.0.0)
IFS=. read -r V1 V2 V3 <<<"$VER"; VCODE=$((V1*10000+V2*100+V3)); echo "    Version $VER (Code $VCODE)"
sed -i -E "s/android:versionCode=\"[0-9]+\"/android:versionCode=\"$VCODE\"/; s/android:versionName=\"[^\"]*\"/android:versionName=\"$VER\"/" AndroidManifest.xml
echo "2/6 Ressourcen";          aapt package -f -m -J "$OUT/gen" -M AndroidManifest.xml -S res -I "$ANDROID_JAR"
echo "3/6 Java kompilieren";    javac -nowarn -source 8 -target 8 -encoding UTF-8 -bootclasspath "$ANDROID_JAR" -classpath "$ANDROID_JAR" \
                                  -d "$OUT/classes" $(find src "$OUT/gen" -name '*.java')
echo "4/6 Dex";                 dalvik-exchange --dex --output="$OUT/classes.dex" "$OUT/classes"
echo "5/6 APK packen";          aapt package -f -M AndroidManifest.xml -S res -A assets -I "$ANDROID_JAR" -F "$OUT/unsigned.apk" -0 arsc --version-code "$VCODE" --version-name "$VER"
                                (cd "$OUT" && aapt add -k unsigned.apk classes.dex >/dev/null)
                                zipalign -f -p 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
echo "6/6 Signieren"
if [ ! -f "$KS" ]; then
  mkdir -p keystore; PW=$(head -c 18 /dev/urandom | base64 | tr -d '/+='); echo "$PW" > keystore/passwort.txt
  keytool -genkeypair -keystore "$KS" -storepass "$PW" -keypass "$PW" -alias stechuhr -keyalg RSA -keysize 2048 \
          -validity 10000 -dname "CN=tnSoft Stechuhr, O=tnSoft, C=DE" >/dev/null 2>&1
fi
PW=$(cat keystore/passwort.txt)
APK="Stechuhr-$VER.apk"
apksigner sign --ks "$KS" --ks-pass "pass:$PW" --ks-key-alias stechuhr --out "$APK" "$OUT/aligned.apk"
apksigner verify --print-certs "$APK" | head -2
echo "Fertig: $(pwd)/$APK (Version $VER)"
