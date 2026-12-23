"""経費アプリ 内勤 小払いコース(新しい入力画面)"""
from courses.ringi_lib import *
from courses.ringi_seed import seed_js, U_OFF  # noqa: F401

COURSE = dict(id='ringi_kobarai', app='経費', title='経費アプリ 内勤 小払い', sites=SITES, device='mobile',
              entry=sso(U_OFF), now='2026-12-10T09:00:00+09:00', chapters=[])
CH = COURSE['chapters']
chapter = make_chapter(CH)

TO_LIST = [click(MENU, wait=500), click(sel('button:has-text("小払い") >> nth=0'), wait=400), click(btn_has('小払い一覧'), wait=1200)]
TO_NEW = TO_LIST + [click(btn_has('新規小払い作成'), wait=1500)]
HEAD = [select(gnu_select(0), 'コアマネジメント事業部'), select(gnu_select(1), '12月 15日締め（12/1〜12/15）'), select(gnu_select(2), '五橋 誠')]
TO_READY = TO_NEW + HEAD
DEST = sheet_label('訪問先')
METHOD = sheet_label('交通手段', 'select')

chapter('kb-open', 'ポータルから小払いを開く', ['ポータル', '小払い', '開く', 'メニュー', '経費・稟議管理'],
        entry=KINTAI, prelude=login('0101'),
        pages=[dict(say='統合業務ポータルで「経費・稟議管理」を押しましょう。', targets=[click(btn_has('経費・稟議管理'), label='経費・稟議管理', wait=3500)]),
               dict(say='最初は稟議の一覧が開きます。左上の「☰」を押してメニューを開きましょう。', targets=[click(MENU, label='☰', wait=600)]),
               dict(say='「小払い」を押しましょう。', targets=[click(sel('button:has-text("小払い") >> nth=0'), label='小払い', wait=500)]),
               dict(say='「小払い一覧」を押しましょう。', targets=[click(btn_has('小払い一覧'), label='小払い一覧', wait=1200)])],
        done='小払いの一覧が開きました。')

chapter('kb-new', '新しい小払いを作る(部署・締め日・承認者)', ['新規', '小払い', '部署', '締め日', '承認者', '始める'],
        prelude=TO_LIST,
        pages=[dict(say='「＋ 新規小払い作成」を押しましょう。', targets=[click(btn_has('新規小払い作成'), label='新規小払い作成', wait=1500)]),
               dict(say='最初に、部署「コアマネジメント事業部」、締め日「12月 15日締め」、承認者「五橋 誠」を選びましょう。',
                    targets=[select(gnu_select(0), 'コアマネジメント事業部', label='部署'), select(gnu_select(1), '12月 15日締め（12/1〜12/15）', label='締め日'),
                             select(gnu_select(2), '五橋 誠', label='承認者')])],
        done='部署・締め日・承認者が決まりました。続けて明細を入れます。')

chapter('kb-taxi', '領収書を撮って旅費交通費を入力する', ['旅費交通費', 'タクシー', '領収書', '撮影', '写真', 'OCR', '交通費'],
        prelude=TO_READY, ocr=[dict(date='2026/12/04', vendor='サンプル交通', amount=1580, items='旅費交通費')],
        pages=[dict(say='「旅費交通費」が選ばれています。下の「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='日付と金額が自動で入りました。交通手段で「タクシー」を選び、訪問先に「本社→B社」と入力しましょう。',
                    targets=[select(METHOD, 'タクシー', label='交通手段'), fill(DEST, '本社→B社', label='訪問先')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='タクシー代が入りました。')

chapter('kb-train', '領収書なしで入力する(電車)', ['領収書なし', '電車', 'バス', '交通費'],
        prelude=TO_READY,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='日付「2026-12-03」、金額「360」、交通手段「電車」、訪問先「仙台駅→長町駅」を入力しましょう。',
                    targets=[fill(DATE, '2026-12-03', label='日付'), fill(AMOUNT, '360', label='金額'), select(METHOD, '電車', label='交通手段'),
                             fill(DEST, '仙台駅→長町駅', label='訪問先')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='電車代が入りました。')

chapter('kb-other', 'その他(消耗品など)を入力する', ['その他', '消耗品', '文具', '備品', '会議費', '交際費', '通信費'],
        prelude=TO_READY, ocr=[dict(date='2026/12/02', vendor='サンプル文具店', amount=1100, items='消耗品費')],
        pages=[dict(say='上の種類から「その他」を押しましょう。', targets=[click(tab('その他'), label='その他', wait=600)]),
               dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='分類で「消耗品費」を選び、内容に「コピー用紙」、支払先に「サンプル文具店」と入力しましょう。',
                    note='会議費・交際費を選んだときは、参加人数・相手先・参加者氏名も入れます。',
                    targets=[select(sheet_label('分類', 'select'), '消耗品費', label='分類'), fill(sheet_label('内容'), 'コピー用紙', label='内容'),
                             fill(sheet_label('支払先'), 'サンプル文具店', label='支払先')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='消耗品費が入りました。')

chapter('kb-car', '自家用車を入力する(メーター)', ['自家用車', '車', 'メーター', '距離', 'ガソリン'],
        prelude=TO_READY,
        pages=[dict(say='上の種類を横にずらして「自家用車」を押しましょう。', targets=[click(tab('自家用車'), label='自家用車', wait=600)]),
               dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='申請日「2026-12-04」、出発時メーター「12000」、帰着時メーター「12036」を入力しましょう。',
                    targets=[fill(DATE, '2026-12-04', label='申請日'), fill(sheet_label('出発時メーター(km)'), '12000', label='出発時メーター'),
                             fill(sheet_label('帰着時メーター(km)'), '12036', label='帰着時メーター')]),
               dict(say='往復距離と金額が出ました。「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='自家用車の分が入りました(往復距離×単価で計算されます)。')

TRAIN = [click(ADD, wait=800), click(NO_RECEIPT, wait=800), fill(DATE, '2026-12-03'), fill(AMOUNT, '360'), select(METHOD, '電車'),
         fill(DEST, '仙台駅→長町駅'), click(ADD_CLOSE, wait=1800)]
chapter('kb-submit', '小払いを申請する', ['申請', '提出', '送る', '承認'],
        prelude=TO_READY + TRAIN, settle=4500,
        pages=[dict(say='明細を確かめて、下の「申請する」を押しましょう。', targets=[click(SUBMIT_BAR, label='申請する', wait=800)]),
               dict(say='確認が出ました。「はい」を押しましょう。', targets=[click(YES, label='はい', wait=4000)])],
        done='申請できました。承認者(五橋 誠)の承認を待ちます。')

ROW_MENU = js("() => document.querySelectorAll('.gnu button.gnu-mn')[0]")
chapter('kb-reject', '差戻しされた小払いを直して出し直す', ['差戻し', '差し戻し', '再申請', '出し直し', '修正', '否認'],
        seed='st_rej_kobarai', prelude=TO_LIST,
        pages=[dict(say='一覧に「差戻し」の小払いがあります。番号「K26-12-15-0101」を押して開きましょう。',
                    targets=[click(sel('span:text-is("K26-12-15-0101")'), label='K26-12-15-0101', wait=2000)]),
               dict(say='差戻しの理由(金額を確認してください)が出ています。「✏️ 再編集して再申請する」を押しましょう。',
                    targets=[click(btn_has('再編集して再申請する'), label='再編集して再申請する', wait=2000)]),
               dict(say='電車代の行の右の「⋯」を押しましょう。', targets=[click(ROW_MENU, label='⋯', wait=500)]),
               dict(say='「✏ 編集」を押しましょう。', targets=[click(sel('.gnu button:has-text("✏ 編集")'), label='編集', wait=800)]),
               dict(say='金額を「380」に直して、「上書き保存」を押しましょう。',
                    targets=[fill(AMOUNT, '380', label='金額'), click(OVERWRITE, label='上書き保存', wait=1800)]),
               dict(say='「申請する」を押しましょう。', targets=[click(SUBMIT_BAR, label='申請する', wait=800)]),
               dict(say='確認が出ました。「はい」を押しましょう。', targets=[click(YES, label='はい', wait=4000)])],
        done='直した内容で出し直しました。もう一度、承認者の承認を待ちます。')


# ---- ここから: ボタン・チェックを全部練習するための章 ----
FILE_PICK = sel('.gnu-sheet label.gnu-o-file')
SHEET_X = sel('.gnu-sheet button.gnu-x')
CONTINUE = sel('.gnu-sheet button.gnu-m:text-is("続けて追加")')
USE = sheet_label('用途', 'select')
CATEGORY = sheet_label('分類', 'select')
OCR_TAXI = [dict(date='2026/12/04', vendor='サンプル交通', amount=1580, items='旅費交通費')]


def upload_file(target, **kw):
    return dict(target, type='upload', input='.gnu-sheet label.gnu-o-file input[type=file] >> nth=0', file=RECEIPT, **kw)


chapter('kb-filter', '一覧を状態でしぼり込む', ['しぼり込み', '絞り込み', 'フィルター', '下書き', '承認待ち', '承認済み', '差戻し', 'すべて', '一覧'],
        seed='st_rej_kobarai', prelude=TO_LIST,
        intro='一覧の上のボタンで、状態ごとに小払いをしぼり込めます。',
        pages=[dict(say='「下書き」を押すと、まだ申請していない小払いだけが出ます。押しましょう。', targets=[click(btn('下書き'), label='下書き', wait=800)]),
               dict(say='「承認待ち」を押すと、承認を待っている小払いだけが出ます。押しましょう。', targets=[click(btn('承認待ち'), label='承認待ち', wait=800)]),
               dict(say='「承認済み」を押すと、承認が終わった小払いだけが出ます。押しましょう。', targets=[click(btn('承認済み'), label='承認済み', wait=800)]),
               dict(say='「差戻し」を押すと、直す必要がある小払いだけが出ます。押しましょう。', targets=[click(btn('差戻し'), label='差戻し', wait=800)]),
               dict(say='「すべて」を押すと、全部出る状態に戻ります。押しましょう。', targets=[click(btn('すべて'), label='すべて', wait=800)])],
        done='一覧のしぼり込みができました。')

chapter('kb-more', '1年より前の小払いを見る', ['もっと前', '過去', '昔', '去年', '1年', '履歴'],
        seed='st_rej_kobarai', prelude=TO_LIST,
        pages=[dict(say='一覧には直近1年の小払いが出ます。もっと前を見るときは「🔄 もっと前のデータを見る」を押します。押しましょう。',
                    targets=[click(btn_has('もっと前のデータを見る'), label='もっと前のデータを見る', wait=1500)])],
        done='1年分さかのぼって一覧に出るようになりました。')

chapter('kb-change', '部署・締め日・承認者を変える', ['変える', '部署', '締め日', '承認者', '間違えた'],
        prelude=TO_READY,
        pages=[dict(say='上の「コアマネジメント事業部 ／ 12月 15日締め ／ 承認者」の下にある「変える」を押しましょう。',
                    targets=[click(btn('変える'), label='変える', wait=800)]),
               dict(say='締め日を「12月 末日締め」に変えましょう。',
                    targets=[select(gnu_select(1), '12月 末日締め（12/16〜12/31）', label='締め日', wait=800)]),
               dict(say='「閉じる」を押しましょう。', targets=[click(btn('閉じる'), label='閉じる', wait=600)])],
        done='締め日を12月 末日締めに変えました。部署・承認者も同じように変えられます。')

chapter('kb-vehicle', '車両費(ガソリン代など)を入力する', ['車両費', 'ガソリン', 'カーシェア', 'レンタカー', '用途', '社用車'],
        prelude=TO_READY, ocr=[dict(date='2026/12/05', vendor='サンプル石油', amount=4200, items='ガソリン')],
        pages=[dict(say='上の種類から「車両費」を押しましょう。', targets=[click(tab('車両費'), label='車両費', wait=600)]),
               dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='用途で「ガソリン」を選び、訪問先に「本社→C社」と入力しましょう。',
                    targets=[select(USE, 'ガソリン', label='用途'), fill(DEST, '本社→C社', label='訪問先')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='車両費が入りました。')

chapter('kb-meeting', '会議費(打ち合わせの飲食代)を入力する', ['会議費', '交際費', '打ち合わせ', '飲食', '昼食', '参加人数', '相手先', '参加者'],
        prelude=TO_READY + [click(tab('その他'), wait=600)], ocr=[dict(date='2026/12/02', vendor='サンプル食堂', amount=3300, items='会議費')],
        intro='会議費・交際費は、参加人数・相手先・参加者の名前も入れます。',
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='分類で「会議費」を選びましょう。', targets=[select(CATEGORY, '会議費', label='分類', wait=600)]),
               dict(say='内容「打ち合わせの昼食」、支払先「サンプル食堂」、参加人数「3」、相手先「B社」、参加者氏名「長町、B社 青葉様、B社 泉様」を入力しましょう。',
                    targets=[fill(sheet_label('内容'), '打ち合わせの昼食', label='内容'), fill(sheet_label('支払先'), 'サンプル食堂', label='支払先'),
                             fill(sheet_label('参加人数'), '3', label='参加人数'), fill(sheet_label('相手先'), 'B社', label='相手先'),
                             fill(sheet_label('参加者氏名'), '長町、B社 青葉様、B社 泉様', label='参加者氏名')]),
               dict(say='領収書に登録番号(Tから始まる番号)があるので、適格請求書は「あり」を押します。押したら「追加して閉じる」を押しましょう。',
                    note='登録番号が無い領収書は「なし」を押します。',
                    targets=[click(sel('.gnu-sheet button:text-is("あり")'), label='あり', wait=300), click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='会議費が入りました。')

chapter('kb-invoice', '適格請求書「なし」を選ぶ', ['適格請求書', 'インボイス', '登録番号', 'なし', 'あり'],
        prelude=TO_READY + [click(tab('その他'), wait=600)], ocr=[dict(date='2026/12/02', vendor='サンプル文具店', amount=1100, items='消耗品費')],
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='分類「消耗品費」、内容「ボールペン」、支払先「サンプル文具店」を入れましょう。',
                    targets=[select(CATEGORY, '消耗品費', label='分類'), fill(sheet_label('内容'), 'ボールペン', label='内容'), fill(sheet_label('支払先'), 'サンプル文具店', label='支払先')]),
               dict(say='この領収書には登録番号(Tから始まる番号)がありません。適格請求書の「なし」を押して、「追加して閉じる」を押しましょう。',
                    targets=[click(sel('.gnu-sheet button:text-is("なし")'), label='なし', wait=300), click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='適格請求書「なし」で入りました。')

chapter('kb-dateclear', '日付を消して入れ直す', ['日付', '消す', '間違えた', '入れ直す'],
        prelude=TO_READY, ocr=OCR_TAXI,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='日付が違っていたので入れ直します。日付の横の「消す」を押しましょう。',
                    targets=[click(sel('.gnu-sheet button:text-is("消す")'), label='消す', wait=500)]),
               dict(say='日付が空になりました。「2026-12-03」を入力しましょう。', targets=[fill(DATE, '2026-12-03', label='日付')])],
        done='日付を入れ直しました。このあと交通手段などを入れて追加します。')

chapter('kb-continue', '続けて何件も入力する', ['続けて追加', '続けて', '何件', '複数', '連続'],
        prelude=TO_READY,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='日付「2026-12-03」、金額「360」、交通手段「電車」、訪問先「仙台駅→長町駅」を入力して、「続けて追加」を押しましょう。',
                    targets=[fill(DATE, '2026-12-03', label='日付'), fill(AMOUNT, '360', label='金額'), select(METHOD, '電車', label='交通手段'),
                             fill(DEST, '仙台駅→長町駅', label='訪問先'), click(CONTINUE, label='続けて追加', wait=1200)]),
               dict(say='1件入って、シートは開いたままです。「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='帰りの分です。日付「2026-12-03」、金額「360」、交通手段「電車」、訪問先「長町駅→仙台駅」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[fill(DATE, '2026-12-03', label='日付'), fill(AMOUNT, '360', label='金額'), select(METHOD, '電車', label='交通手段'),
                             fill(DEST, '長町駅→仙台駅', label='訪問先'), click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='2件続けて入力できました。')

chapter('kb-dayadd', '同じ日の明細を続けて入れる', ['この日に続けて追加', '同じ日', '続けて', '追加'],
        prelude=TO_READY + TRAIN, settle=4500,
        pages=[dict(say='12月3日の明細の下にある「＋ この日に続けて追加」を押しましょう。',
                    targets=[click(vis('button.gnu-add', 0), label='＋ この日に続けて追加', wait=800)]),
               dict(say='「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='日付は入っています。金額「360」、交通手段「電車」、訪問先「長町駅→仙台駅」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[fill(AMOUNT, '360', label='金額'), select(METHOD, '電車', label='交通手段'), fill(DEST, '長町駅→仙台駅', label='訪問先'),
                             click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='同じ日の明細が増えました。')

chapter('kb-close', '入力シートを閉じる', ['閉じる', '✕', 'やめる', 'シート'],
        prelude=TO_READY,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='入れないで閉じるときは、右上の「✕」を押します。押しましょう。', targets=[click(SHEET_X, label='✕', wait=600)])],
        done='入力シートが閉じました。')

chapter('kb-file', '保存してある写真・PDFの領収書を使う', ['写真', 'PDF', 'ファイル', '選ぶ', '領収書'],
        prelude=TO_READY, ocr=OCR_TAXI,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='スマホに入っている写真やPDFの領収書を使うときは「📁 写真・PDFから選ぶ」を押します。押しましょう。',
                    note='体験では、写真を選んだことにして進みます。', targets=[upload_file(FILE_PICK, label='写真・PDFから選ぶ', wait=3000)]),
               dict(say='交通手段「タクシー」、訪問先「本社→B社」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[select(METHOD, 'タクシー', label='交通手段'), fill(DEST, '本社→B社', label='訪問先'), click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='写真から選んだ領収書で明細が入りました。')

RN_AMOUNT = js("() => [...document.querySelectorAll('label')].find(l => l.textContent.trim() === '金額(円)')?.parentElement.querySelector('input')")
chapter('kb-ocrfix', '読み取った内容を直す', ['読み取り', 'OCR', '直す', '間違い', '金額', '修正'],
        prelude=TO_READY, ocr=OCR_TAXI,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='金額が¥1,580と読み取られましたが、本当は¥1,850です。「✏ 読み取り内容を直す」を押しましょう。',
                    targets=[click(sel('.gnu-sheet button:has-text("読み取り内容を直す")'), label='読み取り内容を直す', wait=800)]),
               dict(say='金額(円)を「1850」に直して、「確定して保存」を押しましょう。', note='直さずに閉じるときは「キャンセル」を押します。',
                    targets=[fill(RN_AMOUNT, '1850', label='金額(円)'), click(btn_has('確定して保存'), label='確定して保存', wait=1800)]),
               dict(say='下の金額の欄も「1850」に直し、交通手段「タクシー」、訪問先「本社→B社」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[fill(AMOUNT, '1850', label='金額'), select(METHOD, 'タクシー', label='交通手段'), fill(DEST, '本社→B社', label='訪問先'),
                             click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='読み取った内容を直して、明細を入れました。')

chapter('kb-unlink', '紐づけた領収書を取り替える', ['別の領収書', '取り替え', '間違えた', '撮り直し', '領収書', '削除'],
        prelude=TO_READY, ocr=OCR_TAXI + [dict(date='2026/12/04', vendor='サンプル交通', amount=1240, items='旅費交通費')],
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='違う領収書を撮ってしまいました。「別の領収書にする」を押しましょう。',
                    targets=[click(sel('.gnu-sheet button:has-text("別の領収書にする")'), label='別の領収書にする', wait=1000)]),
               dict(say='さっきの領収書は「まだ使っていない領収書」に移りました。いらないので「✕」を押して消しましょう。', note='確認が出たら「OK」を押します。',
                    targets=[click(vis('.gnu-sheet button.gnu-tb-x', 0), label='✕', wait=1500)]),
               dict(say='正しい領収書を撮り直します。「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)])],
        done='正しい領収書(¥1,240)に取り替えました。このあと交通手段などを入れて追加します。')

chapter('kb-attach', '領収書なしで入れたあとで領収書を付ける', ['領収書を付ける', 'あとから', '後で', '領収書', '付け忘れ'],
        prelude=TO_READY, ocr=OCR_TAXI,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='入力の途中で、領収書があったことに気づきました。「📷 領収書を付ける」を押しましょう。',
                    targets=[click(sel('.gnu-sheet button:has-text("領収書を付ける")'), label='領収書を付ける', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='交通手段「タクシー」、訪問先「本社→B社」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[select(METHOD, 'タクシー', label='交通手段'), fill(DEST, '本社→B社', label='訪問先'), click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='領収書つきの明細が入りました。')

chapter('kb-edit-cancel', '明細の編集をやめる', ['編集', 'キャンセル', 'やめる', '直さない'],
        prelude=TO_READY + TRAIN, settle=4500,
        pages=[dict(say='明細の右の「⋯」を押しましょう。', targets=[click(ROW_MENU, label='⋯', wait=500)]),
               dict(say='「✏ 編集」を押しましょう。', targets=[click(sel('.gnu button:has-text("✏ 編集")'), label='編集', wait=800)]),
               dict(say='直さないことにしました。「キャンセル」を押しましょう。', targets=[click(sel('.gnu-sheet button:text-is("キャンセル")'), label='キャンセル', wait=800)])],
        done='編集をやめました。明細はそのままです。')

chapter('kb-delete', '入れた明細を消す', ['削除', '消す', '取り消し', '間違えた'],
        prelude=TO_READY + TRAIN, settle=4500,
        pages=[dict(say='明細の右の「⋯」を押しましょう。', targets=[click(ROW_MENU, label='⋯', wait=500)]),
               dict(say='「🗑 削除」を押しましょう。', targets=[click(sel('.gnu button:has-text("🗑 削除")'), label='削除', wait=1500)])],
        done='明細を消しました。')

chapter('kb-submit-no', '申請の確認で「いいえ」を押す', ['申請', 'いいえ', 'やめる', 'まだ', '確認'],
        prelude=TO_READY + TRAIN, settle=4500,
        pages=[dict(say='下の「申請する」を押しましょう。', targets=[click(SUBMIT_BAR, label='申請する', wait=800)]),
               dict(say='まだ入れる明細があったので、申請はやめます。「いいえ」を押しましょう。', targets=[click(btn('いいえ'), label='いいえ', wait=800)])],
        done='申請しないで、入力の画面に戻りました。明細は自動で保存されています。')

chapter('kb-back', '入力の画面から一覧に戻る', ['一覧に戻る', '戻る', '一覧'],
        prelude=TO_READY + TRAIN, settle=4500,
        pages=[dict(say='左上の「← 一覧に戻る」を押しましょう。', targets=[click(btn_has('一覧に戻る'), label='一覧に戻る', wait=1500)])],
        done='一覧に戻りました。入れた明細は下書きとして残っています。')

chapter('kb-use-unused', 'まだ使っていない領収書を使う', ['使っていない領収書', '撮ってある', '戻す', '領収書', '選ぶ'],
        prelude=TO_READY, ocr=OCR_TAXI,
        intro='撮ったけれど明細に使っていない領収書は、シートの下に並びます。押すと、その領収書を使えます。',
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='「別の領収書にする」を押しましょう。', targets=[click(sel('.gnu-sheet button:has-text("別の領収書にする")'), label='別の領収書にする', wait=1000)]),
               dict(say='外した領収書は「まだ使っていない領収書」に並びました。やっぱりこの領収書を使うので、写真を押しましょう。',
                    targets=[click(vis('.gnu-sheet .gnu-o-unused button.gnu-th', 0), label='まだ使っていない領収書', wait=1500)])],
        done='まだ使っていない領収書を、この明細に使いました。')
