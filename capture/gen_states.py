"""申請データの状態を、本物の画面の操作で進めて保存する(承認者が差戻した・承認した、社員が報告を出した など)
python gen_states.py <出力名> <元のseed> <ログインするuid> <target> <コースのモジュール> <章id>
  章の前段+全ページの操作を流したあとの approval_requests / approval_actions を data/states.json[出力名] に入れる"""
import json, os, sys, importlib
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from engine import DEVICES, serve, Recorder, run_prelude
from courses import ringi_seed
from courses.ringi_lib import SITES, sso

name, seed, uid, target, modname, cid = sys.argv[1:7]
mod = importlib.import_module(modname)
ch = next(c for c in mod.COURSE['chapters'] if c['id'] == cid)
device = mod.COURSE.get('device', 'mobile')
srvs = [serve(os.path.join(ROOT, d), p) for d, p in SITES]
with sync_playwright() as p:
    br = p.chromium.launch(channel='chrome', args=['--lang=ja-JP'], env={**os.environ, 'LANG': 'ja_JP.UTF-8'})
    ctx = br.new_context(locale='ja-JP', timezone_id='Asia/Tokyo', **DEVICES[device])
    pg = ctx.new_page()
    pg.clock.set_fixed_time(sys.argv[7] if len(sys.argv) > 7 else '2026-12-10T09:00:00+09:00')
    pg.add_init_script(ringi_seed.seed_js(seed))
    if ch.get('ocr'):
        pg.add_init_script('window.__OCR_QUEUE__ = ' + json.dumps(ch['ocr'], ensure_ascii=False) + ';')
    pg.goto(sso(uid, target)); pg.wait_for_timeout(1500)
    rec = Recorder(pg, '_gen', name, device)
    run_prelude(pg, rec, ch['prelude'] + [t for page in ch['pages'] for t in page['targets']])
    pg.wait_for_timeout(2500)
    t = pg.evaluate('() => window.__FAKE_DB__.tables')
    br.close()
for s in srvs: s.shutdown()
path = os.path.join(ROOT, 'courses/data/states.json')
st = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
st[name] = {k: t.get(k, []) for k in ('approval_requests', 'approval_actions')}
json.dump(st, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(name, [(r.get('type'), r.get('status')) for r in st[name]['approval_requests']], len(st[name]['approval_actions']), 'actions')
