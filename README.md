# Stechuhr · tnSoft

Arbeitszeiterfassung auf Deutsch: ein- und ausstempeln, Pausen, Kalender, Auswertungen
für Tag, Woche, Monat und Jahr, Export als CSV und PDF. Alle Daten bleiben auf dem eigenen Gerät.

**Aktuelle Version: 3.1.0**

## Benutzen

| Gerät | So geht's |
|---|---|
| Browser / iPhone | Web-App öffnen: **https://tnsoft69.github.io/Stechuhr/** – auf dem iPhone in Safari „Teilen → Zum Home-Bildschirm“ |
| Android | **https://tnsoft69.github.io/Stechuhr/Stechuhr-3.1.0.apk** auf dem Handy öffnen, herunterladen und antippen (liegt auch unter [download/](download/)) |

Details: [iphone/README.md](iphone/README.md) · [android/README.md](android/README.md)

## Aufbau

- `index.html` – die komplette Web-App (eine Datei, Quelle für alle Varianten)
- `iphone/` – PWA-Build: `python3 build.py` erzeugt `iphone/www/` (wird automatisch auf GitHub Pages veröffentlicht)
- `android/` – WebView-Hülle, `./build.sh` erzeugt `Stechuhr-<Version>.apk`
- `download/Stechuhr-<Version>.apk` – fertige Android-App
- `.github/workflows/pages.yml` – veröffentlicht `iphone/www/` und die APK bei jedem Push auf `main`

## Neue Version

1. In `index.html` die Version `APP_VERSION` erhöhen.
2. `python3 iphone/build.py` und `android/build.sh` ausführen.
3. Änderungen committen und pushen → GitHub Pages aktualisiert sich von selbst.
4. Neue `Stechuhr-<Version>.apk` nach `download/` kopieren (alte Datei löschen) und mit pushen (wird mit veröffentlicht).

Der Android-Signaturschlüssel (`android/keystore/`) liegt bewusst **nicht** im Repository.

© 2026 Thomas Nagel
