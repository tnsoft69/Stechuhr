# Stechuhr – Android-App

Die App ist eine schlanke Android-Hülle (WebView) um die Web-App `../index.html`.
Alles läuft offline: Schriften und PDF-Bibliotheken sind in der App enthalten.

## Installieren
1. `Stechuhr-<Version>.apk` (z. B. `Stechuhr-2.1.0.apk`) aufs Handy kopieren (oder per Mail/Cloud schicken) und antippen.
2. Android fragt einmalig, ob Apps aus dieser Quelle installiert werden dürfen → erlauben.
3. Play Protect warnt evtl., weil die App nicht aus dem Play Store kommt → „Trotzdem installieren“.

## Daten
- Gespeichert wird nur auf dem Gerät (App-Datei `stechuhr.json` + WebView-Speicher).
  Die Claude-Konto-Synchronisierung der Web-Version gibt es in der App nicht.
- Umzug von der Web-Version: dort unter Einstellungen eine Sicherung (JSON) exportieren,
  in der App unter Einstellungen wieder importieren.
- CSV/PDF/Sicherung öffnen den Android-Speicherdialog (z. B. „Downloads“ wählen).

## Neu bauen (nach Änderungen an index.html)
Unter Ubuntu/Debian (oder WSL):
```
sudo apt install openjdk-17-jdk aapt dalvik-exchange zipalign apksigner android-sdk-platform-23 python3
./build.sh            # nimmt ../index.html, erzeugt Stechuhr-<Version>.apk
```
Die Versionsnummer kommt automatisch aus `APP_VERSION` in index.html (z. B. 1.1.0 → Code 10100). Für ein Update dort die Version erhöhen.

**Wichtig:** `keystore/` (Signaturschlüssel + Passwort) gut aufheben. Updates müssen mit
demselben Schlüssel signiert sein, sonst muss die App deinstalliert werden (Daten gehen dabei verloren).
