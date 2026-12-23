"""棚卸し: 各コースの章をたどりながら、途中の画面に出ている「押せるもの・選べるもの・チェック」を全部集め、
章でまだ練習していないものを一覧にする(抜けの洗い出し用)
python inventory.py <コースのモジュール>...   → out_guide/_inventory.json"""
import json, os, sys, importlib
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from engine import DEVICES, serve, Recorder, run_prelude, OUT

SCAN = """() => {
  const vis = (e) => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
    return r.width > 2 && r.height > 2 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05; };
  const out = [];
  const txt = (e) => (e.innerText || e.value || e.getAttribute('aria-label') || e.title || '').replace(/\\s+/g, ' ').trim().slice(0, 40);
  document.querySelectorAll('button, [role=button], a[href], select, input[type=checkbox], input[type=radio], input[type=file], label').forEach((e) => {
    if (!vis(e)) return;
    if (e.tagName === 'LABEL' && !e.querySelector('input[type=checkbox],input[type=radio],input[type=file]')) return;
    let kind = e.tagName === 'SELECT' ? '選択' : e.type === 'checkbox' ? 'チェック' : e.type === 'radio' ? 'ラジオ' : e.type === 'file' ? 'ファイル' : 'ボタン';
    let t = txt(e);
    if (e.tagName === 'SELECT') { const l = e.closest('div')?.querySelector('label'); t = (l ? l.innerText.trim() + ': ' : '') + [...e.options].slice(0, 4).map(o => o.textContent.trim()).join('/'); }
    if (e.tagName === 'INPUT' && e.type === 'checkbox') { const l = e.closest('label'); t = l ? l.innerText.trim().slice(0, 40) : (e.parentElement?.innerText || '').trim().slice(0, 40); }
    if (!t) return;
    out.push(kind + '｜' + t);
  });
  return [...new Set(out)];
}"""


def scan_course(br, modname):
    mod = importlib.import_module(modname)
    course = mod.COURSE
    device = course.get('device', 'mobile')
    seen, used = {}, set()
    for ch in course['chapters']:
        ctx = br.new_context(locale='ja-JP', timezone_id='Asia/Tokyo', **DEVICES[device])
        pg = ctx.new_page()
        pg.clock.set_fixed_time(ch.get('now') or course.get('now', '2026-12-10T09:00:00+09:00'))
        pg.add_init_script(mod.seed_js(ch.get('seed', 'default')))
        if ch.get('ocr'):
            pg.add_init_script('window.__OCR_QUEUE__ = ' + json.dumps(ch['ocr'], ensure_ascii=False) + ';')
        entry = ch.get('entry') or course.get('entry', '/index.html')
        pg.goto(entry if entry.startswith('http') else f"http://127.0.0.1:{(course.get('sites') or [(course.get('site'), course.get('port', 8701))])[0][1]}{entry}")
        pg.wait_for_timeout(1200)
        rec = Recorder(pg, '_inv', ch['id'], device)
        try:
            run_prelude(pg, rec, ch.get('prelude', []))
            for page in ch['pages']:
                pg.wait_for_timeout(400)
                for k in pg.evaluate(SCAN):
                    seen.setdefault(k, ch['title'])
                for i, t in enumerate(page['targets']):
                    rec.mark(t, 950 + i)
                    used.add(pg.locator(f'[data-guide-target="{950 + i}"]').evaluate("e => (e.innerText || e.value || e.getAttribute('aria-label') || '').replace(/\\s+/g,' ').trim().slice(0,40)"))
                    rec.act(t, 950 + i)
            pg.wait_for_timeout(800)
            for k in pg.evaluate(SCAN):
                seen.setdefault(k, ch['title'] + '(終わったあと)')
        except Exception as e:
            print('  scan stopped', ch['id'], str(e).split('\n')[0][:120])
        ctx.close()
    missing = {k: v for k, v in seen.items() if k.split('｜', 1)[1] not in used and not any(u and u in k for u in used)}
    return course['id'], missing


if __name__ == '__main__':
    out = {}
    with sync_playwright() as p:
        br = p.chromium.launch(channel='chrome', args=['--lang=ja-JP'], env={**os.environ, 'LANG': 'ja_JP.UTF-8'})
        for modname in sys.argv[1:]:
            mod = importlib.import_module(modname)
            sites = mod.COURSE.get('sites') or [(mod.COURSE['site'], mod.COURSE.get('port', 8701))]
            srvs = [serve(os.path.join(ROOT, d), port) for d, port in sites]
            cid, missing = scan_course(br, modname)
            out[cid] = missing
            print(cid, len(missing), 'items', flush=True)
            for s in srvs: s.shutdown(); s.server_close()
            os.makedirs(OUT, exist_ok=True)
            json.dump(out, open(os.path.join(OUT, '_inventory.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        br.close()
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(os.path.join(OUT, '_inventory.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
