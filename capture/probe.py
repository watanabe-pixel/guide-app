"""調査用: 偽DBでアプリを開き、操作しながら画面を撮る(シナリオ作り用)
python probe.py <seedモジュール> <variant> <device> <開始パス> '<操作JSON>'
操作: ["click","セレクタ"] / ["fill","セレクタ","値"] / ["select","セレクタ","ラベル"] / ["wait",ms] / ["shot"] / ["upload","セレクタ","ファイル"] / ["eval","js"]
"""
import sys, json, os, importlib, functools, http.server, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from engine import DEVICES


def serve(d, port):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Q, directory=d))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


mod = importlib.import_module(sys.argv[1])
variant, device, start, acts = sys.argv[2], sys.argv[3], sys.argv[4], json.loads(sys.argv[5])
s1 = serve(os.path.join(ROOT, 'site/ringi'), int(os.environ.get('RP', 8711)))
s2 = serve(os.path.join(ROOT, 'site/kintai'), int(os.environ.get('KP', 8721)))
n = 0
with sync_playwright() as p:
    br = p.chromium.launch(channel='chrome', args=['--lang=ja-JP'], env={**os.environ, 'LANG': 'ja_JP.UTF-8'})
    ctx = br.new_context(locale='ja-JP', timezone_id='Asia/Tokyo', **DEVICES[device])
    pg = ctx.new_page()
    pg.clock.set_fixed_time('2026-12-10T09:00:00+09:00')
    pg.add_init_script(mod.seed_js(variant))
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:200]) if m.type in ('error', 'warning') else None)
    pg.on('dialog', lambda d: (errs.append('dialog: ' + d.message[:200]), d.accept()))
    pg.goto(start)
    pg.wait_for_timeout(1500)
    for a in acts:
        k = a[0]
        try:
            if k == 'click': pg.locator(a[1]).first.click(timeout=5000)
            elif k == 'fill': pg.locator(a[1]).first.fill(a[2], timeout=5000)
            elif k == 'select': pg.locator(a[1]).first.select_option(label=a[2], timeout=5000)
            elif k == 'upload': pg.locator(a[1]).first.set_input_files(a[2], timeout=5000)
            elif k == 'wait': pg.wait_for_timeout(a[1])
            elif k == 'eval': print('eval:', pg.evaluate(a[1]))
            elif k == 'shot':
                n += 1
                pg.screenshot(path=f'/tmp/probe_{n}.png', full_page=len(a) > 1)
            if k in ('click', 'fill', 'select', 'upload'): pg.wait_for_timeout(700)
        except Exception as e:
            print('ERR', a, str(e).split('\n')[0])
    log = pg.evaluate('() => (window.__FAKE_LOG__||[]).map(x => x[0] + " " + x[1] + (x[0]=="select" ? " "+x[2] : ""))')
    print('calls:', sorted(set(log)))
    print('errors:', errs[:15])
    br.close()
