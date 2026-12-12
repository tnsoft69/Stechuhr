# Stechuhr fürs iPhone

Die iPhone-Version ist eine **Web-App zum Installieren auf dem Home-Bildschirm** (PWA).
Sie startet mit eigenem Symbol im Vollbild wie eine normale App, läuft auch **ohne Internet**
und speichert alle Daten **nur auf dem iPhone**. Ein Mac, Xcode oder ein Apple-Entwicklerkonto
sind dafür nicht nötig.

Einziger Unterschied zur Android-APK: Apple erlaubt keine Installationsdatei zum Antippen.
Die App muss deshalb einmal unter einer **https-Adresse** im Internet liegen. Nach der
Installation braucht das iPhone diese Adresse nur noch für Updates.

## 1. Einmalig ins Internet stellen (kostenlos)

Inhalt: `Stechuhr-iPhone-<Version>.zip` (z. B. `Stechuhr-iPhone-2.1.0.zip`) (bzw. der Ordner `www/`).

**Variante A: Netlify (am einfachsten)**
1. Kostenloses Konto auf https://app.netlify.com anlegen.
2. „Add new site“ → „Deploy manually“ wählen.
3. Den **entpackten** Ordner `www` in das Feld ziehen.
4. Netlify zeigt eine Adresse wie `https://irgendwas.netlify.app`. Unter
   „Site configuration → Change site name“ z. B. `tnsoft-stechuhr` wählen.

**Variante B: GitHub Pages**
1. Auf https://github.com ein öffentliches Repository anlegen, z. B. `stechuhr`.
2. „Add file → Upload files“, den **Inhalt** von `www/` hochladen (index.html muss oben liegen).
3. Settings → Pages → Branch `main`, Ordner `/ (root)` → Save.
4. Nach 1–2 Minuten: `https://<benutzername>.github.io/stechuhr/`

Hinweis: Die Seite ist öffentlich erreichbar, enthält aber **keine** Arbeitszeiten,
nur das Programm. Jede Person, die sie öffnet, hat ihre eigenen Daten auf ihrem eigenen Gerät.

## 2. Auf dem iPhone installieren
1. Die Adresse in **Safari** öffnen (ab iOS 16.4 geht es auch aus Chrome/Edge).
2. Unten auf **Teilen** (Quadrat mit Pfeil) tippen.
3. **„Zum Home-Bildschirm“** wählen → „Hinzufügen“.
4. Die Stechuhr ab jetzt über das Symbol starten (nicht über Safari).

## Export (CSV, PDF, Sicherung)
Beim Export öffnet sich das iOS-Teilen-Menü: **„In Dateien sichern“**, Mail, AirDrop usw.
Falls zuerst nur eine Leiste „Sichern / Teilen“ erscheint, einmal darauf tippen.

## Daten und Umzug
- Die Daten liegen im Speicher der Home-Bildschirm-App (getrennt von Safari).
- **Wird das Symbol vom Home-Bildschirm gelöscht, sind die Daten weg.**
  Deshalb regelmäßig unter Einstellungen eine Sicherung (JSON) exportieren.
- Umzug von Android/Web: dort Sicherung exportieren, auf dem iPhone in „Dateien“ ablegen
  und in der Stechuhr unter Einstellungen importieren.

## Updates
Nach Änderungen an `../index.html` (Version in `APP_VERSION` erhöhen):
```
python3 build.py
```
Dann den neuen Ordner `www/` genauso wie oben hochladen (Netlify: „Deploys“ → Ordner hineinziehen;
GitHub: Dateien ersetzen). Die App lädt die neue Version beim nächsten Start mit Internet.

## Echte App aus dem App Store?
Ginge auch, braucht aber einen Mac mit Xcode, ein Apple-Developer-Konto (99 $/Jahr) und
Apples Prüfung. Ohne App Store kann eine native App nur über TestFlight (90 Tage gültig)
oder eingeschränkt per Xcode aufs eigene Gerät (7 Tage gültig mit kostenlosem Konto)
installiert werden. Für eine Stechuhr nur für dich bzw. wenige Leute ist die Web-App die
deutlich einfachere Lösung.
