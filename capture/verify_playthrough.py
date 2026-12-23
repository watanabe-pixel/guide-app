"""ガイドの画面で全章を正しく操作して「クリア」まで行けるかを確かめる(撮り直したあとの最終確認)
    GUIDE_URL: next dev(GUIDE_LOCAL_PREVIEW=1)で立てたガイドのURL"""
# 全章を、ガイドの画面で正しく操作して最後(クリア)まで行けるかを確かめる。各章の最初の1回だけ、わざと違う場所を押して案内が出るかも見る
import json, glob, os, sys
ONLY = sys.argv[1:]  # コースidを渡すとそのコースだけ確かめる
from playwright.sync_api import sync_playwright
B=os.environ.get('GUIDE_URL', 'http://127.0.0.1:3100')
res=[]
with sync_playwright() as p:
    br=p.chromium.launch(channel='chrome')
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'content', '*.json'))):
        d=json.load(open(f)); pc=d['device']=='pc'
        if ONLY and d['id'] not in ONLY: continue
        ctx=br.new_context(viewport={'width':1280 if pc else 390,'height':900 if pc else 844})
        pg=ctx.new_page()
        for ch in d['chapters']:
            ok=True; why=''
            try:
                pg.goto(f"{B}/play/{d['id']}/{ch['id']}"); pg.wait_for_selector('main img', timeout=60000); pg.wait_for_timeout(300)
                if pg.locator('text=はじめる').count(): pg.click('text=はじめる')
                # わざと違う場所を押す(画像の左上の隅)
                bb=pg.locator('main img').first.bounding_box(); pg.mouse.click(bb['x']+3, bb['y']+3); pg.wait_for_timeout(150)
                if not pg.locator('text=わかった').count(): ok=False; why='誤操作の案内が出ない'
                else: pg.click('text=わかった')
                for pi,page in enumerate(ch['pages']):
                    pg.wait_for_timeout(250)
                    # 画像が読めているか(ファイルが無い・壊れているときは幅が0になる)
                    pg.wait_for_function("() => { const i = document.querySelector('main img'); return i && i.complete; }", timeout=15000)
                    if not pg.evaluate("() => document.querySelector('main img').naturalWidth") > 0:
                        raise RuntimeError(f'{pi+1}ページ目の画像が読めません: {page["image"]}')
                    ins=pg.locator('main input, main textarea'); sels=pg.locator('main select')
                    fi=si=0
                    for t in page['targets']:
                        if t['type']=='fill': ins.nth(fi).fill(t['value']); fi+=1
                        elif t['type']=='select':
                            opt=next(o for o in t['box']['options'] if o['label']==t['value'] or o['value']==t['value'])
                            sels.nth(si).select_option(value=opt['value']); si+=1
                        else:
                            pg.locator(f'main button[aria-label="{t.get("label") or "操作"}"]').first.click()
                            if t.get('dialogs'): pg.wait_for_timeout(150); pg.locator('main button:text-is("OK")').click()
                        pg.wait_for_timeout(60)
                    pg.wait_for_timeout(800)
                pg.wait_for_selector('text=クリア', timeout=4000)
            except Exception as e:
                ok=False; why=why or str(e).split('\n')[0][:120]
            res.append((d['id'],ch['id'],ok,why))
        ctx.close()
    br.close()
ng=[r for r in res if not r[2]]
print('章数', len(res), 'OK', len(res)-len(ng), 'NG', len(ng))
for r in ng: print('NG', r)
if ng:
    sys.exit(1)
