#!/usr/bin/env python3
"""Erzeugt www/index.html für die iPhone-Web-App (PWA) aus der Web-Version.

Die Web-Version (../index.html) bleibt unverändert. Angepasst wird nur die Kopie:
  * Schriften und PDF-Bibliotheken lokal (offline) statt vom CDN
  * iPhone-Home-Bildschirm: Manifest, PNG-Icon, Vollbild (standalone), Statusleiste
  * Ränder für Notch/Dynamic Island und Home-Leiste (safe-area)
  * Service Worker -> App startet auch ohne Internet
  * Export (CSV/PDF/Sicherung) über das iOS-Teilen-Menü ("In Dateien sichern")
  * Texte "in diesem Browser" -> "auf diesem Gerät"

Aufruf: python3 prepare_pwa.py <quelle/index.html> <ziel/index.html>
"""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding="utf-8").read()


def rep(old, new, count=1):
    global h
    n = h.count(old)
    if n != count:
        sys.exit(f"Patch fehlgeschlagen ({n} statt {count} Treffer): {old[:80]!r}")
    h = h.replace(old, new)


ver = re.search(r"const APP_VERSION='([^']+)'", h).group(1)

# 1) Viewport bis in die Ecken (Notch), Zoom-Sprünge beim Antippen von Feldern vermeiden
rep('<meta name="viewport" content="width=device-width, initial-scale=1">',
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">')

# 2) Schriften lokal + Home-Bildschirm-Angaben
rep('<link rel="preconnect" href="https://fonts.googleapis.com">\n', "")
rep('<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">\n', "")  # Manrope liegt in fonts/fonts.css
rep('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n', "")
rep('<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Outfit:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">',
    '<link href="fonts/fonts.css" rel="stylesheet">\n'
    '<link rel="manifest" href="manifest.webmanifest">\n'
    '<meta name="theme-color" content="#eef0ff" media="(prefers-color-scheme: light)">\n'
    '<meta name="theme-color" content="#100f24" media="(prefers-color-scheme: dark)">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n'
    '<meta name="mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-title" content="Stechuhr">\n'
    '<meta name="apple-mobile-web-app-status-bar-style" content="default">\n'
    '<meta name="format-detection" content="telephone=no">')

# 3) iOS kann keine SVG-Touch-Icons -> PNG
h, n = re.subn(r'<link rel="apple-touch-icon" href="data:image/svg\+xml;base64,[^"]*">',
               '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">', h)
if n != 1:
    sys.exit("Patch fehlgeschlagen: apple-touch-icon")

# 4) Safe-Area-Ränder (Notch/Dynamic Island oben, Querformat seitlich)
rep("</head>",
    "<style>/* iPhone */\n"
    "header.top{padding-top:env(safe-area-inset-top)}\n"
    ".wrap{padding-inline:max(4vw,16px,env(safe-area-inset-left)) max(4vw,16px,env(safe-area-inset-right))}\n"
    "html{-webkit-text-size-adjust:100%;-webkit-tap-highlight-color:transparent}\n"
    "@media(display-mode:standalone){body{overscroll-behavior-y:none}}\n"
    "@media(max-width:600px){input,select,textarea{font-size:max(16px,1em)}}\n"
    ".iosave{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(96px + env(safe-area-inset-bottom));z-index:90;"
    "display:flex;gap:10px;align-items:center;background:#0f2c73;color:#fff;padding:10px 12px 10px 16px;border-radius:16px;"
    "box-shadow:0 10px 30px rgba(4,12,26,.35);font:500 14px Inter,sans-serif;max-width:calc(100vw - 24px)}\n"
    ".iosave span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".iosave button{font:600 14px Inter,sans-serif;border:0;border-radius:10px;padding:8px 12px;background:#fff;color:#0f2c73;flex:none}\n"
    ".iosave button.x{background:transparent;color:#fff;padding:8px 6px}\n"
    "</style>\n</head>")

# 5) PDF-Bibliotheken zuerst aus der App laden
rep("const LIBS=[['https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.2/jspdf.umd.min.js',",
    "const LIBS=[['lib/jspdf.umd.min.js','https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.2/jspdf.umd.min.js',")
rep("['https://cdnjs.cloudflare.com/ajax/libs/jspdf-autotable/3.8.4/jspdf.plugin.autotable.min.js',",
    "['lib/jspdf.plugin.autotable.min.js','https://cdnjs.cloudflare.com/ajax/libs/jspdf-autotable/3.8.4/jspdf.plugin.autotable.min.js',")
rep("const PDFJS=[['https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js',",
    "const PDFJS=[['lib/pdf.worker.min.js','https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js',")
rep("['https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js',",
    "['lib/pdf.min.js','https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js',")

# 6) Export über das iOS-Teilen-Menü (Dateien, Mail, AirDrop ...)
rep("async function saveFile(name,data){\n",
    "async function saveFile(name,data){\n"
    "  const mime=/\\.pdf$/i.test(name)?'application/pdf':/\\.csv$/i.test(name)?'text/csv':/\\.json$/i.test(name)?'application/json':'application/octet-stream';\n"
    "  let file=null;try{file=new File([data],name,{type:mime})}catch{}\n"
    "  if(file&&navigator.canShare?.({files:[file]})){\n"
    "    const share=async()=>{try{await navigator.share({files:[file]});return true}catch(e){if(e?.name==='AbortError')return true;if(e?.name==='NotAllowedError')return false;console.warn(e);return false}};\n"
    "    if(await share())return;\n"
    "    /* Teilen braucht ein frisches Antippen -> kleine Leiste mit Knopf */\n"
    "    document.querySelector('.iosave')?.remove();const bar=document.createElement('div');bar.className='iosave';bar.setAttribute('role','status');\n"
    "    bar.innerHTML='<span></span><button type=\"button\">Sichern / Teilen</button><button type=\"button\" class=\"x\" aria-label=\"Schließen\">✕</button>';\n"
    "    bar.querySelector('span').textContent=name;const[b,x]=bar.querySelectorAll('button');\n"
    "    b.onclick=async()=>{bar.remove();if(!await share())toast('Teilen nicht möglich.')};x.onclick=()=>bar.remove();\n"
    "    document.body.append(bar);setTimeout(()=>bar.remove(),60000);return}\n")

# 7) Service Worker (offline) + dauerhafter Speicher
rep("$('#ver').textContent='v'+APP_VERSION;",
    "$('#ver').textContent='v'+APP_VERSION;\n"
    "if('serviceWorker' in navigator&&location.protocol!=='file:')addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(e=>console.warn('SW',e)));\n"
    "try{navigator.storage?.persist?.()}catch{}")

# 8) Texte
rep("Deine Daten liegen in diesem Browser. Lege regelmäßig eine Sicherung an, besonders vor dem Löschen von Browserdaten.",
    "Deine Daten liegen auf diesem iPhone. Lege regelmäßig eine Sicherung an, besonders bevor du die App vom Home-Bildschirm löschst oder das Gerät wechselst.")
h = h.replace("in diesem Browser", "auf diesem Gerät")

open(dst, "w", encoding="utf-8").write(h)
print("OK:", dst, len(h), "Bytes, Version", ver)
