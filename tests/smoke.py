"""Integration smoke test: B01 migration, profiles, sharing, exercises, planner, draft, media, stats and offline."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright,expect
import tempfile,os,base64
root=Path(__file__).resolve().parents[1]/'app/src/main/assets/www'
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)));Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
 ctx=p.chromium.launch_persistent_context(tmp,executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
 page=ctx.pages[0]; errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.on('dialog',lambda d:d.accept())
 page.goto(url);expect(page.get_by_role('heading',name='Mijn profiel',exact=True)).to_be_visible(timeout=10000)
 # inject a B01 profile and theme using the unchanged schema, then reload
 page.evaluate('''async()=>{let {openDB,repo}=await import('./db.js');let d=await openDB();await repo(d).saveProfile({id:'b01-test',name:'Testtrainer',createdAt:'2026-01-01'}, {id:'app',trainerId:'b01-test',route:'profile',theme:'dark',activeDogId:null});d.close()}''')
 page.reload();expect(page.get_by_text('Testtrainer',exact=True)).to_be_visible()
 def click(a,k=None):
  loc=page.locator(f'[data-act="{a}"]'+(f'[data-id="{k}"]' if k is not None else ''));loc.first.click()
 def fill(n,v):page.locator(f'[name="{n}"]').first.fill(str(v))
 def save(kind):page.locator(f'[data-form="{kind}"] button[type=submit]').click()
 def heading(n):expect(page.get_by_role('heading',name=n,exact=True).first).to_be_visible()
 page.locator('nav [data-route=dogs]').click();click('dogEdit');fill('name','Testhond');fill('breed','Mix');fill('birth','2026-01-01');save('dog');heading('Testhond')
 click('dogView','weights');fill('kg','20');save('weight');expect(page.get_by_role('heading',name='20 kg')).to_be_visible()
 click('dogView','exercises');click('category','Obedience');click('exerciseNew');fill('name','Zit test');fill('goal','Rustig zitten');fill('stepName','Stap een');click('stepAdd');page.locator('[name=stepName]').nth(1).fill('Stap twee');save('exercise');heading('Zit test');click('stepDone');expect(page.locator('[data-act=stepDone]').first).to_have_text('✓')
 click('copyLibrary');expect(page.locator('#message')).to_contain_text('kopie');page.locator('nav [data-route=profile]').click();click('library');click('category','Obedience');heading('Zit test');page.locator('nav [data-route=dogs]').click();click('openDog');click('dogView','planning');click('planEdit');fill('name','Testplan');page.locator('[name=exercise]').first.check();save('plan');heading('Testplan');click('planStart');page.locator('[data-form=sessionStart] button[type=submit]').click();heading('Testplan');click('count','0|ok|1');click('count','0|ok|1');click('count','0|fail|1');fill('sessionNote','Testnotitie');click('saveLeave');page.reload();heading('Testplan');expect(page.locator('[name=sessionNote]')).to_have_value('Testnotitie');click('askMedia');heading('Training vastleggen?');
 png=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=');page.locator('input[name=media]').first.set_input_files({'name':'test.png','mimeType':'image/png','buffer':png});expect(page.locator('.media img')).to_be_visible();click('finish');heading('Testplan');expect(page.locator('.media img')).to_be_visible();click('dogView','diary');heading('Testplan');click('dogView','stats');expect(page.get_by_text('67%',exact=True)).to_be_visible();
 page.locator('nav [data-route=profile]').click();click('trainerEdit','');fill('name','Medetrainer');save('trainer');expect(page.get_by_text('Medetrainer',exact=True)).to_be_visible();click('trainerSwitch','b01-test');page.locator('nav [data-route=dogs]').click();click('openDog');click('dogView','details');page.locator('[name=trainer]').select_option(label='Medetrainer');save('member');expect(page.get_by_text('Medetrainer',exact=True)).to_be_visible();page.locator('nav [data-route=profile]').click();click('trainerSwitch');page.locator('nav [data-route=dogs]').click();click('openDog');click('dogView','details');expect(page.get_by_text('Alleen de eigenaar beheert toegang.')).to_be_visible();expect(page.locator('[data-form=member]')).to_have_count(0);page.locator('nav [data-route=profile]').click();click('library');click('category','Obedience');expect(page.get_by_text('Nog geen oefeningen in deze categorie.')).to_be_visible();
 page.locator('nav [data-route=profile]').click();click('theme');expect(page.locator('html')).to_have_attribute('data-theme','light');page.wait_for_function('!!navigator.serviceWorker.controller');ctx.set_offline(True);page.reload();heading('Mijn profiel');expect(page.locator('html')).to_have_attribute('data-theme','light');ctx.set_offline(False);assert not errors,errors
 print('PASS: B01 migration, profiles, dog, weights, exercise steps, private copy, planning, draft resume, photo, diary, stats, sharing/rights, offline and theme.');ctx.close()
server.shutdown()
