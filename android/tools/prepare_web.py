#!/usr/bin/env python3
"""Erzeugt assets/www/index.html für die Android-App aus der Web-Version.

Die Web-Version (Claude-Artifact) bleibt unverändert. Hier werden nur
Android-spezifische Anpassungen vorgenommen:
  * Schriften und PDF-Bibliotheken lokal (offline) statt vom CDN
  * Speichern über die native Brücke (zusätzliche Kopie in einer App-Datei)
  * Dateiexport (CSV/PDF/Sicherung) über den Android-Speicherdialog
  * Texte "in diesem Browser" -> "auf diesem Gerät"

Aufruf: python3 prepare_web.py <quelle/index.html> <ziel/index.html>
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding="utf-8").read()


def rep(old, new, count=1):
    global h
    n = h.count(old)
    if n != count:
        sys.exit(f"Patch fehlgeschlagen ({n} statt {count} Treffer): {old[:80]!r}")
    h = h.replace(old, new)


# 1) Schriften lokal
rep('<link rel="preconnect" href="https://fonts.googleapis.com">\n', "")
rep('<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">\n', "")  # Manrope liegt in fonts/fonts.css
rep('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n', "")
rep('<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Outfit:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">',
    '<link href="fonts/fonts.css" rel="stylesheet">\n<meta name="theme-color" content="#eef0ff">')

# 2) PDF-Bibliotheken zuerst aus der App laden
rep("const LIBS=[['https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.2/jspdf.umd.min.js',",
    "const LIBS=[['lib/jspdf.umd.min.js','https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.2/jspdf.umd.min.js',")
rep("['https://cdnjs.cloudflare.com/ajax/libs/jspdf-autotable/3.8.4/jspdf.plugin.autotable.min.js',",
    "['lib/jspdf.plugin.autotable.min.js','https://cdnjs.cloudflare.com/ajax/libs/jspdf-autotable/3.8.4/jspdf.plugin.autotable.min.js',")
rep("const PDFJS=[['https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js',",
    "const PDFJS=[['lib/pdf.worker.min.js','https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js',")
rep("['https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js',",
    "['lib/pdf.min.js','https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js',")

# 3) Daten zusätzlich in einer App-Datei sichern (übersteht auch abrupt beendete App)
rep("read(){try{return JSON.parse(localStorage.getItem(LS_KEY)||'null')}catch{return null}},",
    "read(){const A=window.StechuhrAndroid;if(A){try{const t=A.load();if(t)return JSON.parse(t)}catch{}}"
    "try{return JSON.parse(localStorage.getItem(LS_KEY)||'null')}catch{return null}},")
rep("write(){try{localStorage.setItem(LS_KEY,JSON.stringify({v:1,synced:S.synced,settings:S.settings,entries:[...S.entries.values()],absences:[...S.absences.values()]}))}catch{}}",
    "write(){const t=JSON.stringify({v:1,synced:S.synced,settings:S.settings,entries:[...S.entries.values()],absences:[...S.absences.values()]});"
    "try{window.StechuhrAndroid?.store(t)}catch{}try{localStorage.setItem(LS_KEY,t)}catch{}}")

# 4) Dateien über den Android-Speicherdialog sichern
rep("async function saveFile(name,data){\n",
    "async function saveFile(name,data){\n"
    "  if(window.StechuhrAndroid){try{const blob=data instanceof Blob?data:new Blob([data]);"
    "const b64=await new Promise((ok,no)=>{const fr=new FileReader();fr.onload=()=>ok(String(fr.result).split(',')[1]||'');fr.onerror=no;fr.readAsDataURL(blob)});"
    "const mime=/\\.pdf$/i.test(name)?'application/pdf':/\\.csv$/i.test(name)?'text/csv':/\\.json$/i.test(name)?'application/json':'application/octet-stream';"
    "StechuhrAndroid.saveFile(name,mime,b64)}catch(e){console.warn(e);toast('Datei konnte nicht gespeichert werden.')}return}\n")

# 5) Texte
rep("Deine Daten liegen in diesem Browser. Lege regelmäßig eine Sicherung an, besonders vor dem Löschen von Browserdaten.",
    "Deine Daten liegen auf diesem Gerät. Lege regelmäßig eine Sicherung an, besonders bevor du die App deinstallierst oder das Gerät wechselst.")
h = h.replace("in diesem Browser", "auf diesem Gerät")

open(dst, "w", encoding="utf-8").write(h)
print("OK:", dst, len(h), "Bytes")
