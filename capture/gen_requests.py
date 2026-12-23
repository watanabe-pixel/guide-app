"""承認者コース用の申請データを、社員コースの操作を実際に流して作る(本物の画面が書いた行をそのまま使う)
出力: courses/data/requests.json  {name: {approval_requests: [...], approval_actions: [...]}}"""
import json, os, sys, importlib
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from engine import DEVICES, serve, Recorder, run_prelude
from courses import ringi_seed
from courses.ringi_lib import SITES, sso

JOBS = []


def job(name, variant, uid, target, mod, chapter_id, ocr=None):
    JOBS.append((name, variant, uid, target, mod, chapter_id, ocr))


# 社員コースの「申請する」章の前段＋ページ操作をそのまま流す
job('genba', 'base', 'u-emp1', 'keihi', 'courses.ringi_genba', 'g-submit')
job('kobarai', 'base', 'u-off1', 'keihi', 'courses.ringi_kobarai', 'kb-submit')
job('commute', 'commute', 'u-off1', 'commute', 'courses.ringi_commute', 'cm-submit')
job('ringi', 'base', 'u-off1', 'keihi', 'courses.ringi_ringi', 'rg-submit')

out = {}
srvs = [serve(os.path.join(ROOT, d), p) for d, p in SITES]
with sync_playwright() as p:
    br = p.chromium.launch(channel='chrome', args=['--lang=ja-JP'], env={**os.environ, 'LANG': 'ja_JP.UTF-8'})
    for name, variant, uid, target, modname, cid, ocr in JOBS:
        mod = importlib.import_module(modname)
        ch = next(c for c in mod.COURSE['chapters'] if c['id'] == cid)
        ctx = br.new_context(locale='ja-JP', timezone_id='Asia/Tokyo', **DEVICES['mobile'])
        pg = ctx.new_page()
        pg.clock.set_fixed_time('2026-12-10T09:00:00+09:00')
        pg.add_init_script(ringi_seed.seed_js(variant))
        if ch.get('ocr'):
            pg.add_init_script('window.__OCR_QUEUE__ = ' + json.dumps(ch['ocr'], ensure_ascii=False) + ';')
        pg.goto(sso(uid, target))
        pg.wait_for_timeout(1500)
        rec = Recorder(pg, '_gen', name, 'mobile')
        acts = ch['prelude'] + [t for page in ch['pages'] for t in page['targets']]
        run_prelude(pg, rec, acts)
        pg.wait_for_timeout(2500)
        t = pg.evaluate('() => window.__FAKE_DB__.tables')
        out[name] = {k: t.get(k, []) for k in ('approval_requests', 'approval_actions')}
        print(name, [(r.get('type'), r.get('status'), r.get('request_number'), r.get('approver_id')) for r in out[name]['approval_requests']])
        ctx.close()
    br.close()
for s in srvs: s.shutdown()
os.makedirs(os.path.join(ROOT, 'courses/data'), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, 'courses/data/requests.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
