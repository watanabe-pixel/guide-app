"""経費アプリ 内勤 稟議コース(新しい入力画面・5つの段)"""
from courses.ringi_lib import *
from courses.ringi_seed import seed_js, U_OFF  # noqa: F401

COURSE = dict(id='ringi_ringi', app='経費', title='経費アプリ 内勤 稟議', sites=SITES, device='mobile',
              entry=sso(U_OFF), now='2026-12-10T09:00:00+09:00', chapters=[])
CH = COURSE['chapters']
chapter = make_chapter(CH)


def field(label, tag='input'):
    return js(f"() => {{ const l = [...document.querySelectorAll('.gnu-panel label')].find(l => l.textContent.replace('*','').trim() === {label!r}); return l && l.parentElement.querySelector('{tag}'); }}")


def rtype(name):
    return sel(f'button.gnu-rtc:has(span.l:text-is("{name}"))')


NEW = btn_has('新規稟議申請')
NEXT = sel('.gnu-bar button:has-text("次へ")')
SUBMIT = sel('.gnu-bar button:has-text("申請する")')
BASE = [select(field('どの拠点の経費か', 'select'), 'コアマネジメント'), select(field('あなたの所属部署', 'select'), '総務部'),
        select(field('承認者', 'select'), '五橋 誠')]
TO_BASE = [click(NEW, wait=1500), click(rtype('出張'), wait=300), click(NEXT, wait=800)]
TO_DOCS = TO_BASE + BASE + [click(NEXT, wait=1200)]
TO_FIELDS = TO_DOCS + [click(sel('.gnu-panel button:text-is("なし")'), wait=300), click(NEXT, wait=1200)]
FIELDS = [fill(field('件名'), '東京出張(取引先との打合せ)'), fill(field('想定予算額'), '45000'), select(field('支払方法', 'select'), '立替'), fill(field('清算者'), '長町 一郎')]
TRIP = [fill(field('出張先'), '東京都港区'), fill(field('出発日'), '2026-12-17'), fill(field('帰着日'), '2026-12-18')]

chapter('rg-open', 'ポータルから稟議を開く', ['ポータル', '稟議', '開く', '経費・稟議管理'],
        entry=KINTAI, prelude=login('0101'),
        pages=[dict(say='統合業務ポータルで「経費・稟議管理」を押しましょう。', targets=[click(btn_has('経費・稟議管理'), label='経費・稟議管理', wait=3500)])],
        done='稟議の一覧が開きました。自分が申請した稟議がここに並びます。')

chapter('rg-type', '稟議の種別を選ぶ(1 種別)', ['種別', '新規', '稟議', '出張', '接待', '社宅', '慶弔', '始める'],
        intro='稟議は「種別 → 基本 → 書類 → 内容 → 確認」の5つの段で入力します。この章からは出張の稟議を例に進めます。',
        pages=[dict(say='「＋ 新規稟議申請」を押しましょう。', targets=[click(NEW, label='新規稟議申請', wait=1500)]),
               dict(say='稟議の種別を選びます。「出張」を押しましょう。', targets=[click(rtype('出張'), label='出張', wait=400)]),
               dict(say='「次へ →」を押しましょう。', targets=[click(NEXT, label='次へ', wait=800)])],
        done='「2 基本」の段に進みました。')

chapter('rg-base', '拠点・部署・承認者を選ぶ(2 基本)', ['拠点', '部署', '承認者', '期', '基本'],
        prelude=TO_BASE,
        pages=[dict(say='どの拠点の経費か「コアマネジメント」、所属部署「総務部」、承認者「五橋 誠」を選びましょう。計上する期は「当期」のままです。',
                    targets=[select(field('どの拠点の経費か', 'select'), 'コアマネジメント', label='拠点'), select(field('あなたの所属部署', 'select'), '総務部', label='部署'),
                             select(field('承認者', 'select'), '五橋 誠', label='承認者')]),
               dict(say='「次へ →」を押しましょう。', targets=[click(NEXT, label='次へ', wait=1200)])],
        done='「3 書類」の段に進みました。')

chapter('rg-docs', '見積書などの書類の有無を選ぶ(3 書類)', ['書類', '見積書', '添付', 'その他書類', 'あり', 'なし'],
        prelude=TO_DOCS,
        pages=[dict(say='見積書などの書類があるかを選びます。今回は無いので「なし」を押しましょう。',
                    note='書類があるときは「あり」を押して、書類を撮るか選びます。',
                    targets=[click(sel('.gnu-panel button:text-is("なし")'), label='なし', wait=300)]),
               dict(say='「次へ →」を押しましょう。', targets=[click(NEXT, label='次へ', wait=1200)])],
        done='「4 内容」の段に進みました。')

chapter('rg-fields', '稟議の内容を入力する(4 内容)', ['内容', '件名', '予算', '支払方法', '出張先', '出発日', '帰着日', '立替'],
        prelude=TO_FIELDS,
        pages=[dict(say='件名に「東京出張(取引先との打合せ)」、想定予算額に「45000」を入れ、支払方法で「立替」を選びましょう。',
                    targets=[fill(field('件名'), '東京出張(取引先との打合せ)', label='件名'), fill(field('想定予算額'), '45000', label='想定予算額'),
                             select(field('支払方法', 'select'), '立替', label='支払方法', wait=600)]),
               dict(say='立替を選ぶと「清算者」の欄が出ます。清算者に自分の名前「長町 一郎」、出張先に「東京都港区」、出発日「2026-12-17」、帰着日「2026-12-18」を入力しましょう。',
                    targets=[fill(field('清算者'), '長町 一郎', label='清算者'), fill(field('出張先'), '東京都港区', label='出張先'),
                             fill(field('出発日'), '2026-12-17', label='出発日'), fill(field('帰着日'), '2026-12-18', label='帰着日')]),
               dict(say='「次へ →」を押しましょう。', targets=[click(NEXT, label='次へ', wait=1200)])],
        done='「5 確認」の段に進みました。')

chapter('rg-submit', '内容を確かめて申請する(5 確認)', ['確認', '申請', '提出', '下書き', '承認'],
        prelude=TO_FIELDS + FIELDS + TRIP + [click(NEXT, wait=1200)],
        pages=[dict(say='入力した内容が一覧で出ています。確かめて「申請する」を押しましょう。',
                    note='あとで出す場合は「下書き保存」を押すと、一覧に下書きとして残ります。',
                    targets=[click(SUBMIT, label='申請する', wait=4000)])],
        done='申請できました。承認者(五橋 誠)が承認すると、稟議が通ります。')

REPORT_NOW = '2026-12-21T09:00:00+09:00'
RPT = [click(sel('span:text-is("S26Cm-001")'), wait=2000), click(btn_has('報告書を作成する'), wait=2000)]

chapter('rg-reject', '差戻しされた稟議を直して出し直す', ['差戻し', '差し戻し', '再申請', '出し直し', '修正', '否認'],
        seed='st_rej_ringi',
        pages=[dict(say='一覧に「差戻し」の稟議があります。番号「S26Cm-001」を押して開きましょう。',
                    targets=[click(sel('span:text-is("S26Cm-001")'), label='S26Cm-001', wait=2000)]),
               dict(say='下のほうに差戻しの理由(金額を確認してください)が出ています。「✏️ 再編集して再申請する」を押しましょう。',
                    targets=[click(btn_has('再編集して再申請する'), label='再編集して再申請する', wait=2000)]),
               dict(say='想定予算額を「40000」に直しましょう。', targets=[fill(vis('input[placeholder="¥ 0"]'), '40000', label='想定予算額')]),
               dict(say='「再申請する」を押しましょう。', targets=[click(vis('button:has-text("再申請する")'), label='再申請する', wait=4000)])],
        done='直した内容で出し直しました。もう一度、承認者の承認を待ちます。')

chapter('rg-report', '承認された稟議の報告を出す', ['報告', '報告書', '精算', '実績', '出張報告', '報告申請'],
        seed='st_ok_ringi', now=REPORT_NOW,
        intro='稟議が承認されたら、使い終わったあとに「報告書」で実際にかかった金額を出します(出張なら帰ってきてから)。',
        pages=[dict(say='一覧の「承認済み」の稟議「S26Cm-001」を押して開きましょう。', targets=[click(sel('span:text-is("S26Cm-001")'), label='S26Cm-001', wait=2000)]),
               dict(say='一番下の「📝 報告書を作成する」を押しましょう。', targets=[click(btn_has('報告書を作成する'), label='報告書を作成する', wait=2000)]),
               dict(say='支払方法で「立替」を選び、出発日「2026-12-17」、帰着日「2026-12-18」を入力しましょう。',
                    targets=[select(vis('select', 0), '立替', label='支払方法'), fill(vis('input[type=date]', 0), '2026-12-17', label='出発日'),
                             fill(vis('input[type=date]', 1), '2026-12-18', label='帰着日')]),
               dict(say='立替を選ぶと「立替者名」の欄が出ます。自分の名前「長町 一郎」を入力しましょう。',
                    targets=[fill(js("() => { const l = [...document.querySelectorAll('label')].find(l => l.offsetParent && l.textContent.trim().startsWith('立替者名')); return l && l.parentElement.querySelector('input'); }"), '長町 一郎', label='立替者名')]),
               dict(say='交通費明細の1行目に、日付「2026-12-17」、種別「新幹線」、出発「仙台」を入力しましょう。',
                    note='表は横に長いので、実際の画面では横にずらしながら入力します。',
                    targets=[fill(vis('input[type=date]', 2), '2026-12-17', label='交通費の日付'), select(vis('select', 1), '新幹線', label='種別'),
                             fill(vis('input[placeholder="出発"]'), '仙台', label='出発')]),
               dict(say='続けて、到着「東京」、金額「11410」を入力し、領収書は「なし」を選びましょう。',
                    note='領収書があるときは「あり」を選んで、領収書を撮ります。',
                    targets=[fill(vis('input[placeholder="到着"]'), '東京', label='到着'), fill(vis('input[placeholder="¥ 0"]', 0), '11410', label='交通費の金額'),
                             select(vis('select', 2), 'なし', label='交通費の領収書')]),
               dict(say='宿泊費明細の1行目に、日付「2026-12-17」、宿泊先「サンプルホテル東京」を入力しましょう。',
                    targets=[fill(vis('input[type=date]', 3), '2026-12-17', label='宿泊の日付'), fill(vis('input[placeholder="宿泊先"]'), 'サンプルホテル東京', label='宿泊先')]),
               dict(say='続けて、金額「9800」を入力し、領収書は「なし」を選びましょう。',
                    targets=[fill(vis('input[placeholder="¥ 0"]', 1), '9800', label='宿泊費の金額'), select(vis('select', 3), 'なし', label='宿泊費の領収書')]),
               dict(say='その他書類で「なし」を選び、その下の「お金の支払いまたは入金を伴うファイル」も「なし」を押しましょう。',
                    targets=[select(vis('select', 4), 'なし', label='その他書類'), click(vis('button:text-is("なし")'), label='なし', wait=500)]),
               dict(say='「報告を申請する」を押しましょう。', targets=[click(vis('button:has-text("報告を申請する")'), label='報告を申請する', wait=4000)])],
        done='報告を申請しました。承認者が報告を承認すると、この稟議は完了です。')


# ---- ここから: ボタン・チェックを全部練習するための章 ----
def to_fields(t):
    return [click(NEW, wait=1500), click(rtype(t), wait=300), click(NEXT, wait=800)] + BASE + [click(NEXT, wait=1200),
            click(sel('.gnu-panel button:text-is("なし")'), wait=300), click(NEXT, wait=1200)]


TA = lambda label: field(label, 'textarea')  # noqa: E731
PAY_FURI = select(field('支払方法', 'select'), '振込', label='支払方法')
TYPES = [
    ('rg-t-r', '現場・販管', ['現場', '販管', '備品', '購入', '工事'],
     '件名「現場用の安全帯の購入」、想定予算額「60000」、支払方法「振込」、経費種別「現場」、内勤・外勤「外勤」、利用日「2026-12-15」、支払先「サンプル安全用品」、申請内容「A現場の作業員用に安全帯を5本購入」を入力しましょう。',
     [fill(field('件名'), '現場用の安全帯の購入', label='件名'), fill(field('想定予算額'), '60000', label='想定予算額'), PAY_FURI,
      select(field('経費種別', 'select'), '現場', label='経費種別'), select(field('内勤・外勤', 'select'), '外勤', label='内勤・外勤'),
      fill(field('利用日'), '2026-12-15', label='利用日'), fill(field('支払先'), 'サンプル安全用品', label='支払先'),
      fill(TA('申請内容'), 'A現場の作業員用に安全帯を5本購入', label='申請内容')]),
    ('rg-t-sk', '接待・懇親会', ['接待', '懇親会', '飲み会', '会食', '参加人数'],
     '件名「B社との懇親会」、想定予算額「30000」、支払方法「振込」、開催日「2026-12-18」、参加人数「6」を入力しましょう。',
     [fill(field('件名'), 'B社との懇親会', label='件名'), fill(field('想定予算額'), '30000', label='想定予算額'), PAY_FURI,
      fill(field('開催日'), '2026-12-18', label='開催日'), fill(field('参加人数'), '6', label='参加人数')]),
    ('rg-t-sy', '社宅', ['社宅', '住宅', '入居', '家賃', '契約', '寮'],
     '対象社員名「仙台 太郎」、内勤・外勤「外勤」、建物名「サンプルハイツ101」、契約日「2026-12-20」、入居予定日「2027-01-05」、初期費用「150000」、月額費用「60000」、支払方法「振込」を入力しましょう。',
     [fill(field('対象社員名'), '仙台 太郎', label='対象社員名'), select(field('内勤・外勤', 'select'), '外勤', label='内勤・外勤'),
      fill(field('建物名'), 'サンプルハイツ101', label='建物名'), fill(field('契約日'), '2026-12-20', label='契約日'),
      fill(field('入居予定日'), '2027-01-05', label='入居予定日'), fill(field('初期費用'), '150000', label='初期費用'),
      fill(field('月額費用'), '60000', label='月額費用'), PAY_FURI]),
    ('rg-t-h', '褒賞金・特賞', ['褒賞金', '報奨金', '特賞', '特別賞与', '表彰'],
     '経費種別「報奨金」、内勤・外勤「外勤」、対象者氏名「仙台 太郎」、支給日「2026-12-25」、金額「10000」、支払方法「振込」、内容「無事故1年の表彰」を入力しましょう。',
     [select(field('経費種別', 'select'), '報奨金', label='経費種別'), select(field('内勤・外勤', 'select'), '外勤', label='内勤・外勤'),
      fill(field('対象者氏名'), '仙台 太郎', label='対象者氏名'), fill(field('支給日'), '2026-12-25', label='支給日'),
      fill(field('金額'), '10000', label='金額'), PAY_FURI, fill(TA('内容'), '無事故1年の表彰', label='内容')]),
    ('rg-t-c', '慶弔', ['慶弔', '香典', 'お祝い', '結婚', '弔慰'],
     '対象者氏名「仙台 太郎」、内勤・外勤「外勤」、金額「10000」、支払方法「振込」、使用日「2026-12-12」、内容「結婚祝い」を入力しましょう。',
     [fill(field('対象者氏名'), '仙台 太郎', label='対象者氏名'), select(field('内勤・外勤', 'select'), '外勤', label='内勤・外勤'),
      fill(field('金額'), '10000', label='金額'), PAY_FURI, fill(field('使用日'), '2026-12-12', label='使用日'), fill(TA('内容'), '結婚祝い', label='内容')]),
    ('rg-t-b', '媒体', ['媒体', '求人', '広告', '掲載', '募集'],
     '件名「求人広告の掲載」、媒体名「サンプル求人ナビ」、掲載拠点「仙台」、予算総額「80000」、支払方法「振込」、掲載開始日「2027-01-04」、掲載終了日「2027-01-31」を入力しましょう。',
     [fill(field('件名'), '求人広告の掲載', label='件名'), fill(field('媒体名'), 'サンプル求人ナビ', label='媒体名'), fill(field('掲載拠点'), '仙台', label='掲載拠点'),
      fill(field('予算総額'), '80000', label='予算総額'), PAY_FURI, fill(field('掲載開始日'), '2027-01-04', label='掲載開始日'),
      fill(field('掲載終了日'), '2027-01-31', label='掲載終了日')]),
    ('rg-t-t', '退職金', ['退職金', '退職', '支払'],
     '件名「退職金の支払い」、予算総額「500000」、内勤・外勤「外勤」、支払予定日「2027-01-25」、支払社員「泉 三郎」、申請内容「12月末退職分」を入力しましょう。',
     [fill(field('件名'), '退職金の支払い', label='件名'), fill(field('予算総額'), '500000', label='予算総額'),
      select(field('内勤・外勤', 'select'), '外勤', label='内勤・外勤'), fill(field('支払予定日'), '2027-01-25', label='支払予定日'),
      fill(field('支払社員'), '泉 三郎', label='支払社員'), fill(TA('申請内容'), '12月末退職分', label='申請内容')]),
]
for cid, t, kw, say, targets in TYPES:
    chapter(cid, f'{t}の稟議を出す', kw + ['稟議', '種別', t],
            prelude=to_fields(t),
            intro=f'種別「{t}」の稟議です。1〜3の段(種別・基本・書類)は出張と同じように進めて、4 内容の段で入れる項目が変わります。',
            pages=[dict(say=say, targets=targets),
                   dict(say='「次へ →」を押しましょう。', targets=[click(NEXT, label='次へ', wait=1200)]),
                   dict(say='内容を確かめて「申請する」を押しましょう。', targets=[click(SUBMIT, label='申請する', wait=4000)])],
            done=f'{t}の稟議を申請できました。')

chapter('rg-filter', '一覧を状態でしぼり込む', ['しぼり込み', '絞り込み', 'フィルター', '下書き', '承認待ち', '承認済み', '差戻し', '報告', 'すべて'],
        seed='st_rep_rej_ringi', now=REPORT_NOW,
        intro='一覧の上のボタンで、稟議と報告の状態ごとにしぼり込めます。',
        pages=[dict(say='「下書き」を押すと、まだ申請していない稟議が出ます。押しましょう。', targets=[click(btn('下書き'), label='下書き', wait=700)]),
               dict(say='「承認待ち」を押すと、承認を待っている稟議が出ます。押しましょう。', targets=[click(btn('承認待ち'), label='承認待ち', wait=700)]),
               dict(say='「承認済み」を押すと、承認された(報告がまだの)稟議が出ます。押しましょう。', targets=[click(btn('承認済み'), label='承認済み', wait=700)]),
               dict(say='「差戻し」を押すと、差戻しされた稟議が出ます。押しましょう。', targets=[click(btn('差戻し'), label='差戻し', wait=700)]),
               dict(say='「報告承認待ち」を押すと、報告を出して承認を待っている稟議が出ます。押しましょう。', targets=[click(btn('報告承認待ち'), label='報告承認待ち', wait=700)]),
               dict(say='「報告差戻し」を押すと、報告を差戻された稟議が出ます。押しましょう。', targets=[click(btn('報告差戻し'), label='報告差戻し', wait=700)]),
               dict(say='「報告承認済み」を押すと、報告まで終わった稟議が出ます。押しましょう。', targets=[click(btn('報告承認済み'), label='報告承認済み', wait=700)]),
               dict(say='「すべて」を押すと、全部出る状態に戻ります。押しましょう。', targets=[click(btn('すべて'), label='すべて', wait=700)])],
        done='一覧のしぼり込みができました。')

chapter('rg-more', '1年より前の稟議を見る', ['もっと前', '過去', '昔', '去年', '1年', '履歴'],
        seed='st_rej_ringi',
        pages=[dict(say='一覧には直近1年の稟議が出ます。もっと前を見るときは「🔄 もっと前のデータを見る」を押します。押しましょう。',
                    targets=[click(btn_has('もっと前のデータを見る'), label='もっと前のデータを見る', wait=1500)])],
        done='1年分さかのぼって一覧に出るようになりました。')

chapter('rg-period', '計上する期を変える', ['期', '計上', '前期', '次期', '当期', '決算'],
        prelude=TO_BASE,
        intro='稟議は、ふつうは今の期(当期)で計上します。前の期や次の期の分を出すときだけ変えます。',
        pages=[dict(say='「計上する期」を「前期」に変えましょう。', targets=[select(field('計上する期', 'select'), '前期 (12期 / 25)', label='計上する期')]),
               dict(say='拠点「コアマネジメント」、部署「総務部」、承認者「五橋 誠」を選んで、「次へ →」を押しましょう。',
                    targets=BASE[:2] + [BASE[2], click(NEXT, label='次へ', wait=1200)])],
        done='前期で計上する稟議として進みました。')

DOC_CAM = dict(sel('.gnu-panel label.gnu-o-cam'), type='upload', input='.gnu-panel label.gnu-o-cam input[type=file] >> nth=0', file=RECEIPT)
DOC_FILE = dict(sel('.gnu-panel label.gnu-o-file'), type='upload', input='.gnu-panel label.gnu-o-file input[type=file] >> nth=0', file=RECEIPT)
chapter('rg-docs-cam', '見積書を撮って付ける(3 書類)', ['書類', '見積書', '撮る', '写真', '添付', 'あり', '業者見積書'],
        prelude=TO_DOCS,
        pages=[dict(say='見積書があるので「あり」を押しましょう。', targets=[click(sel('.gnu-panel button:text-is("あり")'), label='あり', wait=600)]),
               dict(say='書類の種類で「業者見積書」を押しましょう。',
                    note='契約書・請求書・注文書なども、同じように種類を選んでから撮ります。',
                    targets=[click(sel('.gnu-panel button:has-text("業者見積書")'), label='業者見積書', wait=400)]),
               dict(say='「📷 書類を撮る」を押しましょう。', note='体験では、撮ったことにして進みます。', targets=[dict(DOC_CAM, label='書類を撮る', wait=3500)]),
               dict(say='取引先・金額・日付が読み取られました。読み取った金額(¥45,000)を想定予算額に入れるか聞かれています。「入れる」を押しましょう。',
                    targets=[click(vis('button:text-is("入れる")'), label='入れる', wait=800)]),
               dict(say='「次へ →」を押しましょう。', targets=[click(NEXT, label='次へ', wait=1200)])],
        done='見積書を付けて「4 内容」の段に進みました。想定予算額に¥45,000が入っています。')

chapter('rg-docs-file', 'PDFの請求書を選んで付ける(3 書類)', ['書類', '請求書', 'PDF', 'ファイル', '選ぶ', '添付', '業者請求書'],
        prelude=TO_DOCS,
        pages=[dict(say='「あり」を押しましょう。', targets=[click(sel('.gnu-panel button:text-is("あり")'), label='あり', wait=600)]),
               dict(say='書類の種類で「業者請求書」を押しましょう。', targets=[click(sel('.gnu-panel button:has-text("業者請求書")'), label='業者請求書', wait=400)]),
               dict(say='メールで届いたPDFなどを使うときは「📁 PDF・写真から選ぶ」を押します。押しましょう。', note='体験では、選んだことにして進みます。',
                    targets=[dict(DOC_FILE, label='PDF・写真から選ぶ', wait=3500)]),
               dict(say='読み取った金額を想定予算額に入れるか聞かれています。予算は自分で入れるので「入れない」を押しましょう。',
                    targets=[click(vis('button:text-is("入れない")'), label='入れない', wait=800)]),
               dict(say='読み取った内容が違っていたときは「✏ 直す」で直せます。今回はこのまま「次へ →」を押しましょう。',
                    targets=[click(NEXT, label='次へ', wait=1200)])],
        done='請求書を付けて「4 内容」の段に進みました。')

TO_CONFIRM = TO_FIELDS + FIELDS + TRIP + [click(NEXT, wait=1200)]
chapter('rg-fix', '確認の段から入力を直す(直す)', ['直す', '修正', '確認', '戻る', '間違い'],
        prelude=TO_CONFIRM,
        pages=[dict(say='「内容」の欄の右の「直す」を押すと、その段に戻って直せます。押しましょう。',
                    targets=[click(vis('button:text-is("直す")', 3), label='直す', wait=1200)]),
               dict(say='「4 内容」の段に戻りました。想定予算額を「40000」に直しましょう。', targets=[fill(field('想定予算額'), '40000', label='想定予算額')]),
               dict(say='「次へ →」を押して、確認の段に進みましょう。', targets=[click(NEXT, label='次へ', wait=1200)])],
        done='直した内容で確認の段に戻りました。')

chapter('rg-steps', '段を行き来する(1〜5・← 戻る)', ['戻る', '段', 'ステップ', '行き来', '前の段'],
        prelude=TO_CONFIRM,
        intro='上の「1 種別」〜「5 確認」のうち、もう通った段を押すとその段に戻れます。下の「← 戻る」で1つ前の段に戻れます。',
        pages=[dict(say='上の「3 書類」を押しましょう。', targets=[click(sel('.gnu-steps2 button:has-text("3 書類")'), label='3 書類', wait=1000)]),
               dict(say='「3 書類」の段に戻りました。下の「← 戻る」を押すと、1つ前の「2 基本」に戻ります。押しましょう。',
                    targets=[click(sel('.gnu-bar button:has-text("戻る")'), label='← 戻る', wait=1000)]),
               dict(say='上の「1 種別」を押しましょう。', note='種別を変えると、入力した内容は消えます。',
                    targets=[click(sel('.gnu-steps2 button:has-text("1 種別")'), label='1 種別', wait=1000)]),
               dict(say='「1 種別」の段に戻りました。種別は変えないので「次へ →」を押しましょう。', targets=[click(NEXT, label='次へ', wait=1000)])],
        done='段を行き来できました。「次へ →」で進めば、入力した内容はそのまま残っています。')

chapter('rg-draft', '下書き保存して、あとから出す', ['下書き', '保存', 'あとで', '途中'],
        prelude=TO_CONFIRM,
        pages=[dict(say='すぐに出さないときは、下の「下書き保存」を押します。押しましょう。', targets=[click(vis('button:has-text("下書き保存")'), label='下書き保存', wait=2500)]),
               dict(say='一覧に「下書き」で残りました。続きを入れるときは、この稟議「S26Cm-001」を押して開きます。押しましょう。',
                    targets=[click(sel('span:text-is("S26Cm-001")'), label='S26Cm-001', wait=2000)])],
        done='下書きを開きました。続きから入力して申請できます。')

RPT_REDO = [click(sel('span:text-is("S26Cm-001")'), wait=2000), click(btn_has('報告書を再編集して再申請する'), wait=2000)]
chapter('rg-report-redo', '差戻しされた報告に領収書を付けて出し直す', ['報告', '報告差戻し', '差戻し', '領収書', '出し直し', '再申請'],
        seed='st_rep_rej_ringi', now=REPORT_NOW, ocr=[dict(date='2026/12/17', vendor='サンプルホテル東京', amount=9800, items='宿泊費')],
        pages=[dict(say='一覧の「報告差戻し」の稟議「S26Cm-001」を押して開きましょう。', targets=[click(sel('span:text-is("S26Cm-001")'), label='S26Cm-001', wait=2000)]),
               dict(say='差戻しの理由(宿泊費の領収書を付けてください)が出ています。「✏️ 報告書を再編集して再申請する」を押しましょう。',
                    targets=[click(btn_has('報告書を再編集して再申請する'), label='報告書を再編集して再申請する', wait=2000)]),
               dict(say='宿泊費の行の領収書を「あり」に変えましょう。', targets=[select(vis('select', 3), 'あり', label='宿泊費の領収書', wait=800)]),
               dict(say='領収書の「📷 カメラで撮影」を押しましょう。', note=PHOTO_NOTE,
                    targets=[dict(sel('label:has-text("カメラで撮影") >> visible=true >> nth=0'), type='upload', input='label:has-text("カメラで撮影") input[type=file] >> nth=0', file=RECEIPT, label='カメラで撮影', wait=3500)]),
               dict(say='読み取った領収書を、宿泊費の行に紐づけます。宿泊費の行の「領収書を選択(必須)」で、いま撮った領収書を選びましょう。',
                    targets=[select(vis('select:has(option:text-is("領収書を選択(必須)"))', 0), 'r20261217サンプルホテル東京_9800長町一郎a', label='紐づける領収書')]),
               dict(say='「報告を申請する」を押しましょう。', targets=[click(vis('button:has-text("報告を申請する")'), label='報告を申請する', wait=4000)])],
        done='領収書を付けて、報告を出し直しました。')

chapter('rg-report-row', '報告の明細の行を足して下書き保存する', ['報告', '行追加', '行', '足す', '帰り', '下書き保存', 'ファイル'],
        seed='st_rep_rej_ringi', now=REPORT_NOW, prelude=RPT_REDO, ocr=[dict(date='2026/12/18', vendor='サンプル鉄道', amount=11410, items='新幹線')],
        pages=[dict(say='帰りの新幹線代が抜けていました。交通費明細の「＋ 行追加」を押しましょう。', targets=[click(vis('button:has-text("＋ 行追加")', 0), label='＋ 行追加', wait=800)]),
               dict(say='2行目に、日付「2026-12-18」、種別「新幹線」、出発「東京」を入力しましょう。',
                    targets=[fill(vis('input[type=date]', 3), '2026-12-18', label='日付'), select(vis('select', 3), '新幹線', label='種別'),
                             fill(vis('input[placeholder="出発"]', 1), '東京', label='出発')]),
               dict(say='続けて、到着「仙台」、金額「11410」を入力して、領収書を「あり」にしましょう。',
                    targets=[fill(vis('input[placeholder="到着"]', 1), '仙台', label='到着'), fill(vis('input[placeholder="¥ 0"]', 1), '11410', label='金額'),
                             select(vis('select', 4), 'あり', label='領収書', wait=800)]),
               dict(say='スマホに入っている領収書の写真を使うので「📁 ファイルを選択」を押しましょう。', note='体験では、選んだことにして進みます。',
                    targets=[dict(sel('label:has-text("ファイルを選択") >> visible=true >> nth=0'), type='upload', input='label:has-text("ファイルを選択") input[type=file] >> nth=0', file=RECEIPT, label='ファイルを選択', wait=3500)]),
               dict(say='2行目の「領収書を選択(必須)」で、いま選んだ領収書を選んで紐づけましょう。',
                    targets=[select(vis('select:has(option:text-is("領収書を選択(必須)"))', 0), 'r20261218サンプル鉄道_11410長町一郎a', label='紐づける領収書')]),
               dict(say='続きはあとで出すので、「下書き保存」を押しましょう。', targets=[click(vis('button:has-text("下書き保存")'), label='下書き保存', wait=2500)])],
        done='行を足して下書き保存しました。続きから入力して「報告を申請する」で出します。')

# ---- 書類の種類(見本の業者見積書・業者請求書以外の10種類) ----
DOC_TYPES = [('k', '契約書', '契約開始日', ['契約', '契約書']), ('st', '支払通知書', '発行日', ['支払通知', '通知書']),
             ('cm', '注文書', '注文日', ['注文', '発注']), ('cu', '注文請書', '注文請日', ['注文請書', '請書', '受注']),
             ('m', '自社見積書', '見積作成日', ['自社見積', '見積書', '見積']), ('s', '自社請求書', '請求書発行日', ['自社請求', '請求書', '請求']),
             ('ms', '未分類書類', '日付', ['未分類', 'その他の書類', 'どれにも当たらない']),
             ('gst', '業者支払通知書', '発行日', ['業者支払通知', '支払通知']), ('cf', '口座振替通知書', '発行日', ['口座振替', '引き落とし', '振替通知']),
             ('rss', '稟議証明書類', '発行日', ['証明', '写真', '懇親会の写真', '慶弔', '証拠'])]
DOC_ARI = click(sel('.gnu-panel button:text-is("あり")'), label='あり', wait=600)
for code, label, dlabel, kw in DOC_TYPES:
    pages = [dict(say='「あり」を押しましょう。', targets=[DOC_ARI]),
             dict(say=f'書類の種類で「{label}」を押しましょう。', note=f'{label}からは「{dlabel}」を読み取ります。' if code != 'rss' else None,
                  targets=[click(sel(f'.gnu-panel button.gnu-od-t:has-text("{label}") >> nth=0'), label=label, wait=400)]),
             dict(say='「📷 書類を撮る」を押しましょう。', note='体験では、撮ったことにして進みます。', targets=[dict(DOC_CAM, label='書類を撮る', wait=3500)])]
    if code == 'rss':
        pages.append(dict(say='稟議証明書類は読み取りをしないで、そのまま保存されます。「次へ →」を押しましょう。', targets=[click(NEXT, label='次へ', wait=1200)]))
    else:
        pages += [dict(say='読み取った金額を想定予算額に入れるか聞かれています。予算は自分で入れるので「入れない」を押しましょう。',
                       targets=[click(vis('button:text-is("入れない")'), label='入れない', wait=800)]),
                  dict(say='アップロード済みに入りました。「次へ →」を押しましょう。', targets=[click(NEXT, label='次へ', wait=1200)])]
    for pg in pages:
        if pg.get('note') is None:
            pg.pop('note', None)
    chapter(f'rg-doc-{code}', f'{label}を付ける(3 書類)', kw + ['書類', '添付', label],
            prelude=TO_DOCS, pages=pages,
            done=f'{label}を付けて「4 内容」の段に進みました。')

TO_DOC_UP = TO_DOCS + [DOC_ARI, click(sel('.gnu-panel button.gnu-od-t:has-text("業者見積書")'), wait=400), dict(DOC_CAM, wait=3500),
                       click(vis('button:text-is("入れない")'), wait=800)]
RN = lambda lab: js(f"() => [...document.querySelectorAll('label')].find(l => l.textContent.trim() === '{lab}')?.parentElement.querySelector('input,select')")  # noqa: E731
chapter('rg-docs-fix', '読み取った書類の内容を直す(✏ 直す)', ['直す', '読み取り', '間違い', '取引先', '金額', '日付', '書類'],
        prelude=TO_DOC_UP,
        intro='書類の読み取りが間違っていたときは「✏ 直す」で直します。直すと、保存される名前も付け直されます。',
        pages=[dict(say='アップロード済みの書類の「✏ 直す」を押しましょう。', targets=[click(vis('button:has-text("✏ 直す")'), label='✏ 直す', wait=1000)]),
               dict(say='取引先を「サンプル商事株式会社」、金額(円)を「48000」に直しましょう。',
                    targets=[fill(RN('取引先'), 'サンプル商事株式会社', label='取引先'), fill(RN('金額(円)'), '48000', label='金額(円)')]),
               dict(say='日付も違っていました。日付の横の「消す」を押しましょう。', targets=[click(vis('button:text-is("消す")'), label='消す', wait=400)]),
               dict(say='「2026-12-05」を入力して、「確定して保存」を押しましょう。', note='直さずに閉じるときは「キャンセル」を押します。',
                    targets=[fill(sel('input[type=date]:visible >> nth=-1'), '2026-12-05', label='日付'),
                             click(btn_has('確定して保存'), label='確定して保存', wait=1800)])],
        done='書類の内容を直して保存しました。')

chapter('rg-docs-fix-type', '書類の種類を選び間違えたとき', ['種類', '間違えた', '直す', '書類', '選び直し'],
        prelude=TO_DOC_UP,
        pages=[dict(say='本当は請求書なのに「業者見積書」で撮ってしまいました。「✏ 直す」を押しましょう。',
                    targets=[click(vis('button:has-text("✏ 直す")'), label='✏ 直す', wait=1000)]),
               dict(say='書類の種類を「業者請求書」に変えて、「確定して保存」を押しましょう。',
                    targets=[select(RN('書類の種類'), '業者請求書', label='書類の種類'), click(btn_has('確定して保存'), label='確定して保存', wait=1800)])],
        done='書類の種類を業者請求書に直しました。')

chapter('rg-docs-fix-cancel', '書類を直すのをやめる', ['キャンセル', 'やめる', '直す', '書類'],
        prelude=TO_DOC_UP,
        pages=[dict(say='「✏ 直す」を押しましょう。', targets=[click(vis('button:has-text("✏ 直す")'), label='✏ 直す', wait=1000)]),
               dict(say='直さないことにしました。「キャンセル」を押しましょう。', targets=[click(vis('button:text-is("キャンセル")'), label='キャンセル', wait=800)])],
        done='直さずに閉じました。')

chapter('rg-docs-del', '付けた書類を消す(✕)', ['削除', '消す', '✕', '間違えた', '書類'],
        prelude=TO_DOC_UP,
        pages=[dict(say='違う書類を付けてしまいました。書類の右の「✕」を押しましょう。', note='確認が出たら「OK」を押します。BOXのファイルも消えます(BOXのゴミ箱から戻せます)。',
                    targets=[click(vis('button.gnu-od-x'), label='✕', wait=1500)])],
        done='書類を消しました。')
