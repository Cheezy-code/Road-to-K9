"""Browser smoke test; requires playwright and Chromium (CHROMIUM env optional)."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os, tempfile
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets/www'
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
try:
 with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
  ctx=p.chromium.launch_persistent_context(tmp,executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'],viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
  page=ctx.pages[0]; errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
  page.goto(url);page.get_by_role('heading',name='Welkom',exact=True).wait_for()
  page.get_by_role('button',name='Profiel',exact=False).last.click();page.locator('#name').fill('Testtrainer');page.get_by_role('button',name='Naam opslaan').click();page.get_by_text('Profiel opgeslagen.',exact=True).wait_for()
  page.locator('#toggle').click();page.wait_for_function("document.documentElement.dataset.theme==='light'")
  page.reload();page.wait_for_function("document.documentElement.dataset.theme==='light'");assert page.locator('#name').input_value()=='Testtrainer'
  page.locator('#toggle').click();page.wait_for_function("document.documentElement.dataset.theme==='dark'")
  for route,title in [('home','Welkom, Testtrainer'),('academy','K9 Academy'),('dogs','Mijn honden'),('profile','Mijn profiel')]:
   page.locator(f'nav [data-route={route}]').click();page.get_by_role('heading',name=title,exact=True).wait_for()
  page.wait_for_function('!!navigator.serviceWorker.controller');ctx.set_offline(True);page.reload();page.locator('#name').wait_for();assert page.locator('#name').input_value()=='Testtrainer';assert page.evaluate("document.documentElement.dataset.theme")=='dark';ctx.set_offline(False)
  stores=page.evaluate("new Promise((res,rej)=>{const r=indexedDB.open('road-to-k9');r.onsuccess=()=>{res(Array.from(r.result.objectStoreNames));r.result.close()};r.onerror=()=>rej(r.error)})")
  assert len(stores)==27, stores
  assert not errors,errors
  ctx.close()
 print('PASS: navigation, IndexedDB (27 stores), trainer and theme after reload, offline PWA reload; no JavaScript page errors.')
finally: server.shutdown()
