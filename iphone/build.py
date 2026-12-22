#!/usr/bin/env python3
"""Baut die iPhone-Web-App (PWA) nach www/ und packt sie als Stechuhr-iPhone-<Version>.zip.

Aufruf (Windows, Mac oder Linux, nur Python 3 nötig):   python3 build.py
Quelle ist ../index.html. Die Version kommt aus APP_VERSION.
"""
import json, os, re, shutil, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # stechuhr/
SRC = os.path.join(ROOT, "index.html")
ANDROID_WWW = os.path.join(ROOT, "android", "assets", "www")   # Schriften + jsPDF liegen dort schon
OUT = os.path.join(HERE, "www")
ver = re.search(r"const APP_VERSION='([^']+)'", open(SRC, encoding="utf-8").read()).group(1)
ZIP = os.path.join(HERE, f"Stechuhr-iPhone-{ver}.zip")

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(os.path.join(OUT, "icons"))
subprocess.run([sys.executable, os.path.join(HERE, "tools", "prepare_pwa.py"), SRC, os.path.join(OUT, "index.html")], check=True)
shutil.copytree(os.path.join(ANDROID_WWW, "fonts"), os.path.join(OUT, "fonts"))
shutil.copytree(os.path.join(ANDROID_WWW, "lib"), os.path.join(OUT, "lib"))
for n in ("apple-touch-icon.png", "icon-192.png", "icon-512.png"):
    shutil.copy(os.path.join(HERE, "icon", n), os.path.join(OUT, "icons", n))

manifest = {
    "name": "Stechuhr · tnSoft",
    "short_name": "Stechuhr",
    "description": "Arbeitszeiterfassung: stempeln, Kalender, Auswertungen, CSV/PDF",
    "lang": "de",
    "id": "./",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "orientation": "any",
    "background_color": "#eaf3ff",
    "theme_color": "#eaf3ff",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    ],
}
json.dump(manifest, open(os.path.join(OUT, "manifest.webmanifest"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

files = []
for dp, _, fns in os.walk(OUT):
    for fn in fns:
        rel = os.path.relpath(os.path.join(dp, fn), OUT).replace(os.sep, "/")
        if rel != "sw.js":
            files.append(rel)
files.sort()
shell = ["./"] + [f for f in files if f != "index.html"] + ["index.html"]

sw = f"""/* Stechuhr {ver} – Offline-Cache. Wird bei jedem Build neu erzeugt. */
const CACHE='stechuhr-{ver}';
const FILES={json.dumps(shell)};
self.addEventListener('install',e=>{{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('stechuhr-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{
  const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  if(r.mode==='navigate'){{ // App-Seite: online neueste Version, offline aus dem Cache
    e.respondWith(fetch(r).then(res=>{{const c=res.clone();caches.open(CACHE).then(k=>k.put('index.html',c));return res}}).catch(()=>caches.match('index.html',{{ignoreSearch:true}})));return}}
  e.respondWith(caches.match(r,{{ignoreSearch:true}}).then(hit=>hit||fetch(r)));
}});
"""
open(os.path.join(OUT, "sw.js"), "w", encoding="utf-8").write(sw)

with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for dp, _, fns in os.walk(OUT):
        for fn in fns:
            p = os.path.join(dp, fn)
            z.write(p, os.path.relpath(p, OUT))
print(f"OK: Stechuhr {ver} -> {OUT} und {ZIP}")
