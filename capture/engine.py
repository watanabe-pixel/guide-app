"""操作ガイドの撮影エンジン
本物のアプリ(偽Supabase)をブラウザで動かし、シナリオどおりに操作しながら
ページごとにスクショ + 操作対象の位置(判定の当たり枠)を記録する。

出力: out_guide/<course>/<chapter>/<NN>.webp と out_guide/<course>.json
"""
import json, os, sys, io, time, importlib, http.server, threading, functools
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('GUIDE_OUT') or os.path.join(ROOT, 'out_guide')

DEVICES = {
    'mobile': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True),
    'pc': dict(viewport={'width': 1366, 'height': 800}, device_scale_factor=1.5),
}


def serve(directory, port):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=directory)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


FIND_JS = """
([spec, n]) => {
  const vis = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  let el = null;
  if (spec.js) el = (new Function('return (' + spec.js + ')'))()();
  if (!el) return false;
  document.querySelectorAll('[data-guide-target="' + n + '"]').forEach(e => e.removeAttribute('data-guide-target'));
  el.setAttribute('data-guide-target', String(n));
  return true;
}
"""

BOX_JS = """
(n) => {
  const el = document.querySelector('[data-guide-target="' + n + '"]');
  if (!el) return null;
  const r = el.getBoundingClientRect();
  const out = { x: r.left, y: r.top, w: r.width, h: r.height,
    tag: el.tagName.toLowerCase(), type: el.type || '' };
  if (el.tagName === 'SELECT') out.options = Array.from(el.options).map(o => ({ value: o.value, label: o.textContent.trim() }));
  const cs = getComputedStyle(el);
  let bg = cs.backgroundColor, e = el;
  while ((bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent') && e.parentElement) { e = e.parentElement; bg = getComputedStyle(e).backgroundColor; }
  out.style = { color: cs.color, fontSize: cs.fontSize, fontWeight: cs.fontWeight, paddingLeft: cs.paddingLeft, textAlign: cs.textAlign,
    background: bg, radius: cs.borderRadius, opacity: cs.opacity };
  out.fixed = (() => { let e = el; while (e) { if (getComputedStyle(e).position === 'fixed') return true; e = e.parentElement; } return false; })();
  return out;
}
"""


SCROLL_JS = """el => {
  const r = el.getBoundingClientRect();
  const cx = r.left + r.width / 2, cy = r.top + Math.min(r.height / 2, 12);
  const hit = document.elementFromPoint(cx, cy);
  const covered = !hit || !(hit === el || el.contains(hit) || hit.contains(el) || (hit.tagName === 'LABEL' && hit.contains(el)));
  if (covered || r.top < 0 || r.bottom > innerHeight) el.scrollIntoView({block: 'center'});
}"""


class Recorder:
    def __init__(self, page, course_id, chapter_id, device):
        self.page = page
        self.dir = os.path.join(OUT, course_id, chapter_id)
        os.makedirs(self.dir, exist_ok=True)
        self.n = 0
        self.device = device
        self.dialogs = []
        page.on('dialog', self._on_dialog)

    def _on_dialog(self, d):
        self.dialogs.append({'type': d.type, 'message': d.message})
        d.accept()

    def settle(self, ms=500):
        self.page.wait_for_timeout(ms)

    def shot(self):
        self.n += 1
        name = f'{self.n:02d}.webp'
        self.page.mouse.move(1, 1)
        self.page.evaluate("() => document.activeElement && document.activeElement.blur && document.activeElement.blur()")
        self.page.wait_for_timeout(150)
        png = self.page.screenshot(animations='disabled', caret='hide')
        im = Image.open(io.BytesIO(png)).convert('RGB')
        im.save(os.path.join(self.dir, name), 'WEBP', quality=82, method=6)
        dpr = DEVICES[self.device]['device_scale_factor']
        return name, round(im.width / dpr), round(im.height / dpr)

    def mark(self, spec, n):
        if 'sel' in spec:
            loc = self.page.locator(spec['sel']).first
            loc.wait_for(state='visible', timeout=8000)
            loc.evaluate("(el, n) => { document.querySelectorAll('[data-guide-target=\"'+n+'\"]').forEach(e=>e.removeAttribute('data-guide-target')); el.setAttribute('data-guide-target', String(n)); }", n)
            return True
        for _ in range(40):
            if self.page.evaluate(FIND_JS, [spec, n]):
                return True
            self.page.wait_for_timeout(200)
        raise RuntimeError(f'target not found: {spec}')

    def act(self, spec, n):
        loc = self.page.locator(f'[data-guide-target="{n}"]')
        t = spec['type']
        before = len(self.dialogs)
        if t == 'fill':
            loc.fill(spec['value'])
        elif t == 'select':
            loc.select_option(label=spec['value'])
        elif t == 'check':
            loc.check()
        elif t == 'click':
            loc.click()
        elif t == 'upload':
            # 見える部品(撮る/選ぶボタン)の代わりに、隠れたファイル入力へ画像を入れる
            self.page.locator(spec['input']).first.set_input_files(spec['file'])
        self.settle(spec.get('wait', 600))
        return self.dialogs[before:]


def run_prelude(page, rec, actions):
    for i, a in enumerate(actions):
        rec.mark(a, 900 + i)
        rec.act(a, 900 + i)


def record_chapter(browser, base_url, course, ch, seed_js):
    device = course.get('device', 'mobile')
    ctx = browser.new_context(locale='ja-JP', timezone_id='Asia/Tokyo', **DEVICES[device])
    # 経費アプリのログアウトは本番の勤怠アプリ(https://kintai.on-s.co.jp/?logout=1)へ移る作り。撮影では手元の勤怠アプリへ向ける
    ctx.route('https://kintai.on-s.co.jp/**', lambda r: r.fulfill(status=302, headers={'Location': 'http://127.0.0.1:8721/index.html?logout=1'}))
    page = ctx.new_page()
    page.clock.set_fixed_time(ch.get('now') or course.get('now', '2026-12-10T09:00:00+09:00'))
    page.add_init_script(seed_js(ch.get('seed', 'default')))
    if ch.get('ocr'):
        page.add_init_script('window.__OCR_QUEUE__ = ' + json.dumps(ch['ocr'], ensure_ascii=False) + ';')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    entry = ch.get('entry') or course.get('entry', '/index.html')
    page.goto(entry if entry.startswith('http') else base_url + entry)
    rec = Recorder(page, course['id'], ch['id'], device)
    rec.settle(1200)
    run_prelude(page, rec, ch.get('prelude', []))
    rec.settle(ch.get('settle', 800))
    pages_out = []
    for pg in ch['pages']:
        # まず全ターゲットの位置を取る(操作前の画面)。操作はターゲット順に行う
        if pg.get('scroll_to'):
            rec.mark(pg['scroll_to'], 800)
            page.locator('[data-guide-target="800"]').scroll_into_view_if_needed()
        rec.settle(pg.get('wait_before', 300))
        boxes = []
        for i, t in enumerate(pg['targets']):
            rec.mark(t, i)
            page.locator(f'[data-guide-target="{i}"]').evaluate(SCROLL_JS)
        rec.settle(250)
        for i, t in enumerate(pg['targets']):
            boxes.append(page.evaluate(BOX_JS, i))
        img, w, h = rec.shot()
        targets = []
        dialogs_after = []
        for i, t in enumerate(pg['targets']):
            # 前のターゲットの操作で後ろの要素が動く場合があるので、操作直前に取り直す
            rec.mark(t, i)
            ds = rec.act(t, i)
            item = {k: v for k, v in t.items() if k not in ('sel', 'js', 'wait', 'input', 'file')}
            item['box'] = boxes[i]
            if ds:
                item['dialogs'] = ds
            targets.append(item)
        pages_out.append({'image': img, 'width': w, 'height': h, 'say': pg['say'], 'targets': targets,
                          **({'note': pg['note']} if pg.get('note') else {})})
    rec.settle(900)
    img, w, h = rec.shot()
    final = {'image': img, 'width': w, 'height': h, 'say': ch.get('done', 'この章はクリアです。')}
    ctx.close()
    if errors:
        print('  pageerror:', errors[:3])
    return {'id': ch['id'], 'title': ch['title'], 'keywords': ch.get('keywords', []), 'intro': ch.get('intro', ''),
            'device': device, 'pages': pages_out, 'final': final}


def main(module_name, only=None):
    mod = importlib.import_module(module_name)
    course = mod.COURSE
    sites = course.get('sites') or [(course['site'], course.get('port', 8701))]
    srvs = [serve(os.path.join(ROOT, d), port) for d, port in sites]
    base = f"http://127.0.0.1:{sites[0][1]}"
    out = {'id': course['id'], 'app': course['app'], 'title': course['title'], 'device': course.get('device', 'mobile'), 'chapters': []}
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, course['id'] + '.json')
    failures = []
    old = {}
    if only and os.path.exists(path):
        old = {c['id']: c for c in json.load(open(path, encoding='utf-8'))['chapters']}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', args=['--font-render-hinting=none', '--lang=ja-JP'],
                                    env={**os.environ, 'LANG': 'ja_JP.UTF-8', 'LANGUAGE': 'ja'})
        for ch in course['chapters']:
            if only and ch['id'] not in only:
                out['chapters'].append(old.get(ch['id']) or {'id': ch['id'], 'title': ch['title'], 'pages': []})
                continue
            t0 = time.time()
            print('recording', ch['id'], ch['title'], flush=True)
            try:
                out['chapters'].append(record_chapter(browser, base, course, ch, mod.seed_js))
                print(f'  ok {time.time()-t0:.1f}s', flush=True)
            except Exception as e:
                # 1章が止まっても残りの章は撮る。止まった章は一覧に残し、最後に失敗で終わる(PRは作らない)
                msg = str(e).split('\n')[0][:300]
                print(f'  NG {msg}', flush=True)
                failures.append(f"{course['id']} / {ch['id']} {ch['title']} : {msg}")
                out['chapters'].append(old.get(ch['id']) or {'id': ch['id'], 'title': ch['title'], 'pages': []})
        browser.close()
    for s_ in srvs: s_.shutdown(); s_.server_close()
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote', path)
    if failures:
        with open(os.path.join(OUT, '_failures.txt'), 'a', encoding='utf-8') as f:
            f.write('\n'.join(failures) + '\n')
        sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:] or None)
