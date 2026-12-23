"""経費シナリオ用の部品"""
import os
from courses.kintai_lib import sel, js, click, fill, select, btn, btn_has, login  # noqa: F401

RINGI = 'http://127.0.0.1:8711/index.html'
KINTAI = 'http://127.0.0.1:8721/index.html'
SITES = [('site/ringi', 8711), ('site/kintai', 8721)]
RECEIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site', 'receipt.jpg')


def sso(uid, target='keihi'):
    """勤怠のポータルから入ったのと同じ状態で経費アプリを開くURL(前段用)"""
    return f'{RINGI}#access_token=fake-access-{uid}&refresh_token=x&sso=1&target={target}'


def upload(target, **kw):
    return dict(target, type='upload', input='.gnu-sheet input[type=file] >> nth=0', file=RECEIPT, **kw)


def sheet_label(label, tag='input'):
    """新しい入力画面のシート内で、ラベルの下の入力欄"""
    return js(f"() => {{ const l = [...document.querySelectorAll('.gnu-sheet .gnu-f label')].find(l => l.textContent.trim() === {label!r}); return l && l.parentElement.querySelector('{tag}'); }}")


def text_el(text, scope='body'):
    """文字を含む一番内側の、押せる要素(button / label / role=button / onClick 付き)"""
    return js(f"() => {{ const all = [...document.querySelectorAll('{scope} *')].filter(e => e.children.length === 0 && e.textContent.trim().includes({text!r})); for (const e of all) {{ let x = e; while (x && x !== document.body) {{ if (x.tagName === 'BUTTON' || x.tagName === 'LABEL' || x.getAttribute('role') === 'button' || getComputedStyle(x).cursor === 'pointer') return x; x = x.parentElement; }} }} return null; }}")


NEW_GENBA = btn_has('新規経費精算')
ADD = sel('.gnu-bar button:has-text("＋ 明細を追加")')
SUBMIT_BAR = sel('.gnu-bar button:has-text("申請する")')
YES = btn('はい')
ADD_CLOSE = sel('.gnu-sheet button:has-text("追加して閉じる")')
ROUND = sel('.gnu-sheet button:has-text("往復で追加")')
OVERWRITE = sel('.gnu-sheet button:has-text("上書き保存")')
DATE = sel('.gnu-sheet input[type=date]')
KM = sel('.gnu-sheet input[placeholder=km]')
AMOUNT = sel('.gnu-sheet input[placeholder="¥"]')
FROM = sel('.gnu-sheet input[placeholder="例）A現場"]')
TO = sel('.gnu-sheet input[placeholder="例）D駅"]')
TRANSPORT = sheet_label('交通手段', 'select')
CONTENT = sheet_label('内容', 'select')
NOTE_IN = sheet_label('備考')
TAKE_PHOTO = sel('.gnu-sheet label.gnu-o-cam')
NO_RECEIPT = sel('.gnu-sheet button:has-text("領収書なしで入力")')
BY_CAR = sel('.gnu-sheet button:has-text("自家用車で入力")')


def tab(name):
    return sel(f'button[role=tab]:has-text("{name}")')


MENU = sel('button:text-is("☰")')


def gnu_select(n):
    """新しい入力画面の上の選択欄(シートの外)の n 番目"""
    return js(f"() => [...document.querySelectorAll('.gnu select')].filter(s => !s.closest('.gnu-sheet'))[{n}]")


def make_chapter(CH):
    def chapter(cid, title, keywords, pages, seed='base', prelude=None, intro='', done=None, entry=None, ocr=None, settle=None, now=None):
        c = dict(id=cid, title=title, keywords=keywords, seed=seed, prelude=prelude or [], pages=pages, intro=intro,
                 done=done or 'この章はクリアです。')
        if entry: c['entry'] = entry
        if ocr: c['ocr'] = ocr
        if settle: c['settle'] = settle
        if now: c['now'] = now
        CH.append(c)
    return chapter


PHOTO_NOTE = '体験では、写真を選んだことにして進みます。実際はカメラが開くので、領収書を撮ってください。'


def vis(css, n=0):
    """見えている要素の n 番目(Playwright の :visible)"""
    return sel(f'{css}:visible >> nth={n}')
