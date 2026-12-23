"""経費アプリ 内勤 通勤費コース(新しい入力画面)"""
from courses.ringi_lib import *
from courses.ringi_seed import seed_js, U_OFF  # noqa: F401

COURSE = dict(id='ringi_commute', app='経費', title='経費アプリ 内勤 通勤費', sites=SITES, device='mobile',
              entry=sso(U_OFF, 'commute'), now='2026-12-10T09:00:00+09:00', chapters=[])
CH = COURSE['chapters']
chapter = make_chapter(CH)

NEW = btn_has('新規申請')
TO_NEW = [click(NEW, wait=1500)]
C_FROM = sheet_label('出発地')
C_TO = sheet_label('到着地')
C_TRANS = sheet_label('交通手段', 'select')

chapter('cm-open', 'ポータルから通勤費を開く', ['ポータル', '通勤費', '開く', '交通費', '定期'],
        entry=KINTAI, prelude=login('0101'), seed='commute',
        intro='内勤の方は、統合業務ポータルに「通勤費」のボタンがあります。',
        pages=[dict(say='統合業務ポータルで「通勤費」を押しましょう。', targets=[click(btn_has('通勤費'), label='通勤費', wait=3500)])],
        done='通勤費の一覧が開きました。')

chapter('cm-new', '新しい通勤費の申請を始める', ['新規', '通勤費', '締め月', '承認者', '始める'],
        seed='commute',
        pages=[dict(say='「＋ 新規申請」を押しましょう。', targets=[click(NEW, label='新規申請', wait=1500)])],
        done='通勤費の画面が開きました。上に締め月と承認者が出ます。締め月が違うときは「変える」で直します。')

chapter('cm-pass', '定期券を領収書で入力する', ['定期', '定期券', '領収書', '撮影', '写真', 'OCR', '電車'],
        seed='commute', prelude=TO_NEW, ocr=[dict(date='2026/12/01', vendor='サンプル鉄道', amount=9800, items='定期券')],
        pages=[dict(say='下の「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='日付と金額が入りました。交通手段で「定期券」を選び、出発地「長町駅」、到着地「仙台駅」と入力しましょう。',
                    targets=[select(C_TRANS, '定期券', label='交通手段'), fill(C_FROM, '長町駅', label='出発地'), fill(C_TO, '仙台駅', label='到着地')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='定期券の代金が入りました。')

chapter('cm-bus', '領収書なしで入力する(バス)', ['領収書なし', 'バス', '電車', 'IC'],
        seed='commute', prelude=TO_NEW,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='日付「2026-12-07」、金額「230」、交通手段「バス」、出発地「自宅」、到着地「長町駅」を入力しましょう。',
                    targets=[fill(DATE, '2026-12-07', label='日付'), fill(AMOUNT, '230', label='金額'), select(C_TRANS, 'バス', label='交通手段'),
                             fill(C_FROM, '自宅', label='出発地'), fill(C_TO, '長町駅', label='到着地')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='バス代が入りました。')

BUS = [click(ADD, wait=800), click(NO_RECEIPT, wait=800), fill(DATE, '2026-12-07'), fill(AMOUNT, '230'), select(C_TRANS, 'バス'),
       fill(C_FROM, '自宅'), fill(C_TO, '長町駅'), click(ADD_CLOSE, wait=1800)]
chapter('cm-submit', '通勤費を申請する', ['申請', '提出', '送る', '承認'],
        seed='commute', prelude=TO_NEW + BUS, settle=4500,
        pages=[dict(say='明細を確かめて、下の「申請する」を押しましょう。', targets=[click(SUBMIT_BAR, label='申請する', wait=800)]),
               dict(say='確認が出ました。「はい」を押しましょう。', targets=[click(YES, label='はい', wait=4000)])],
        done='申請できました。承認者の承認を待ちます。')

ROW_MENU = js("() => document.querySelectorAll('.gnu button.gnu-mn')[0]")
chapter('cm-reject', '差戻しされた通勤費を直して出し直す', ['差戻し', '差し戻し', '再申請', '出し直し', '修正', '否認'],
        seed='st_rej_commute',
        pages=[dict(say='一覧に「差戻し」の通勤費があります。番号「NT26-12-0101」を押して開きましょう。',
                    targets=[click(sel('td:text-is("NT26-12-0101")'), label='NT26-12-0101', wait=2000)]),
               dict(say='入力の画面が開きました。バス代の行の右の「⋯」を押しましょう。', targets=[click(ROW_MENU, label='⋯', wait=500)]),
               dict(say='「✏ 編集」を押しましょう。', targets=[click(sel('.gnu button:has-text("✏ 編集")'), label='編集', wait=800)]),
               dict(say='金額を「250」に直して、「上書き保存」を押しましょう。',
                    targets=[fill(AMOUNT, '250', label='金額'), click(OVERWRITE, label='上書き保存', wait=1800)]),
               dict(say='「申請する」を押しましょう。', targets=[click(SUBMIT_BAR, label='申請する', wait=800)]),
               dict(say='確認が出ました。「はい」を押しましょう。', targets=[click(YES, label='はい', wait=4000)])],
        done='直した内容で出し直しました。もう一度、承認者の承認を待ちます。')


# ---- ここから: ボタン・チェックを全部練習するための章 ----
FILE_PICK = sel('.gnu-sheet label.gnu-o-file')
SHEET_X = sel('.gnu-sheet button.gnu-x')
CONTINUE = sel('.gnu-sheet button.gnu-m:text-is("続けて追加")')
OCR_PASS = [dict(date='2026/12/01', vendor='サンプル鉄道', amount=9800, items='定期券')]
RN_AMOUNT = js("() => [...document.querySelectorAll('label')].find(l => l.textContent.trim() === '金額(円)')?.parentElement.querySelector('input')")
READY = TO_NEW + BUS


def upload_file(target, **kw):
    return dict(target, type='upload', input='.gnu-sheet label.gnu-o-file input[type=file] >> nth=0', file=RECEIPT, **kw)


chapter('cm-filter', '一覧を状態でしぼり込む', ['しぼり込み', '絞り込み', 'フィルター', '下書き', '承認待ち', '承認済み', '差戻し', 'すべて', '一覧'],
        seed='st_rej_commute',
        intro='一覧の上のボタンで、状態ごとに申請をしぼり込めます。',
        pages=[dict(say='「下書き」を押すと、まだ申請していない分だけが出ます。押しましょう。', targets=[click(btn('下書き'), label='下書き', wait=800)]),
               dict(say='「承認待ち」を押すと、承認を待っている分だけが出ます。押しましょう。', targets=[click(btn('承認待ち'), label='承認待ち', wait=800)]),
               dict(say='「承認済み」を押すと、承認が終わった分だけが出ます。押しましょう。', targets=[click(btn('承認済み'), label='承認済み', wait=800)]),
               dict(say='「差戻し済み」を押すと、直す必要がある分だけが出ます。押しましょう。', targets=[click(btn('差戻し済み'), label='差戻し済み', wait=800)]),
               dict(say='「すべて」を押すと、全部出る状態に戻ります。押しましょう。', targets=[click(btn('すべて'), label='すべて', wait=800)])],
        done='一覧のしぼり込みができました。')

chapter('cm-more', '1年より前の申請を見る', ['もっと前', '過去', '昔', '去年', '1年', '履歴'],
        seed='st_rej_commute',
        pages=[dict(say='一覧には直近1年の申請が出ます。もっと前を見るときは「🔄 もっと前のデータを見る」を押します。押しましょう。',
                    targets=[click(btn_has('もっと前のデータを見る'), label='もっと前のデータを見る', wait=1500)])],
        done='1年分さかのぼって一覧に出るようになりました。')

chapter('cm-change', '締め月を変える', ['変える', '締め月', '先月', '月', '間違えた'],
        seed='commute', prelude=TO_NEW,
        pages=[dict(say='上の締め月の下にある「変える」を押しましょう。', targets=[click(btn('変える'), label='変える', wait=800)]),
               dict(say='締め月を「2026年11月締め」に変えましょう。',
                    targets=[select(sel('.gnu select:has(option:text-is("締め月：2026年11月締め"))'), '締め月：2026年11月締め', label='締め月', wait=1000)]),
               dict(say='「閉じる」を押しましょう。', targets=[click(btn('閉じる'), label='閉じる', wait=600)])],
        done='締め月を2026年11月締めに変えました。')

chapter('cm-continue', '続けて何件も入力する', ['続けて追加', '続けて', '何件', '複数', '往復', '帰り'],
        seed='commute', prelude=TO_NEW,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='行きの分です。日付「2026-12-07」、金額「230」、交通手段「バス」、出発地「自宅」、到着地「長町駅」を入力して、「続けて追加」を押しましょう。',
                    targets=[fill(DATE, '2026-12-07', label='日付'), fill(AMOUNT, '230', label='金額'), select(C_TRANS, 'バス', label='交通手段'),
                             fill(C_FROM, '自宅', label='出発地'), fill(C_TO, '長町駅', label='到着地'), click(CONTINUE, label='続けて追加', wait=1200)]),
               dict(say='シートは開いたままです。「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='帰りの分です。日付「2026-12-07」、金額「230」、交通手段「バス」、出発地「長町駅」、到着地「自宅」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[fill(DATE, '2026-12-07', label='日付'), fill(AMOUNT, '230', label='金額'), select(C_TRANS, 'バス', label='交通手段'),
                             fill(C_FROM, '長町駅', label='出発地'), fill(C_TO, '自宅', label='到着地'), click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='2件続けて入力できました。')

chapter('cm-dayadd', '同じ日の明細を続けて入れる', ['この日に続けて追加', '同じ日', '続けて', '帰り'],
        seed='commute', prelude=READY, settle=4500,
        pages=[dict(say='12月7日の明細の下にある「＋ この日に続けて追加」を押しましょう。',
                    targets=[click(vis('button.gnu-add', 0), label='＋ この日に続けて追加', wait=800)]),
               dict(say='「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='日付は入っています。帰りの分の金額「230」、交通手段「バス」、出発地「長町駅」、到着地「自宅」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[fill(AMOUNT, '230', label='金額'), select(C_TRANS, 'バス', label='交通手段'), fill(C_FROM, '長町駅', label='出発地'),
                             fill(C_TO, '自宅', label='到着地'), click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='同じ日の明細が増えました。')

chapter('cm-close', '入力シートを閉じる', ['閉じる', '✕', 'やめる', 'シート'],
        seed='commute', prelude=TO_NEW,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='入れないで閉じるときは、右上の「✕」を押します。押しましょう。', targets=[click(SHEET_X, label='✕', wait=600)])],
        done='入力シートが閉じました。')

chapter('cm-file', '保存してある写真・PDFの領収書を使う', ['写真', 'PDF', 'ファイル', '選ぶ', '領収書', '定期券'],
        seed='commute', prelude=TO_NEW, ocr=OCR_PASS,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='スマホに入っている写真やPDFの領収書を使うときは「📁 写真・PDFから選ぶ」を押します。押しましょう。',
                    note='体験では、写真を選んだことにして進みます。', targets=[upload_file(FILE_PICK, label='写真・PDFから選ぶ', wait=3000)]),
               dict(say='交通手段「定期券」、出発地「長町駅」、到着地「仙台駅」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[select(C_TRANS, '定期券', label='交通手段'), fill(C_FROM, '長町駅', label='出発地'), fill(C_TO, '仙台駅', label='到着地'),
                             click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='写真から選んだ領収書で明細が入りました。')

chapter('cm-ocrfix', '読み取った内容を直す', ['読み取り', 'OCR', '直す', '間違い', '金額', '修正'],
        seed='commute', prelude=TO_NEW, ocr=OCR_PASS,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='金額が¥9,800と読み取られましたが、本当は¥9,890です。「✏ 読み取り内容を直す」を押しましょう。',
                    targets=[click(sel('.gnu-sheet button:has-text("読み取り内容を直す")'), label='読み取り内容を直す', wait=800)]),
               dict(say='金額(円)を「9890」に直して、「確定して保存」を押しましょう。', note='直さずに閉じるときは「キャンセル」を押します。',
                    targets=[fill(RN_AMOUNT, '9890', label='金額(円)'), click(btn_has('確定して保存'), label='確定して保存', wait=1800)]),
               dict(say='下の金額の欄も「9890」に直し、交通手段「定期券」、出発地「長町駅」、到着地「仙台駅」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[fill(AMOUNT, '9890', label='金額'), select(C_TRANS, '定期券', label='交通手段'), fill(C_FROM, '長町駅', label='出発地'),
                             fill(C_TO, '仙台駅', label='到着地'), click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='読み取った内容を直して、明細を入れました。')

chapter('cm-unlink', '紐づけた領収書を取り替える', ['別の領収書', '取り替え', '間違えた', '撮り直し', '領収書', '削除'],
        seed='commute', prelude=TO_NEW, ocr=OCR_PASS + [dict(date='2026/12/01', vendor='サンプル交通', amount=6200, items='定期券')],
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='違う領収書を撮ってしまいました。「別の領収書にする」を押しましょう。',
                    targets=[click(sel('.gnu-sheet button:has-text("別の領収書にする")'), label='別の領収書にする', wait=1000)]),
               dict(say='さっきの領収書は「まだ使っていない領収書」に移りました。いらないので「✕」を押して消しましょう。', note='確認が出たら「OK」を押します。',
                    targets=[click(vis('.gnu-sheet button.gnu-tb-x', 0), label='✕', wait=1500)]),
               dict(say='正しい領収書を撮り直します。「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)])],
        done='正しい領収書(¥6,200)に取り替えました。このあと交通手段などを入れて追加します。')

chapter('cm-attach', '領収書なしで入れたあとで領収書を付ける', ['領収書を付ける', 'あとから', '後で', '領収書', '付け忘れ'],
        seed='commute', prelude=TO_NEW, ocr=OCR_PASS,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='入力の途中で、定期券の領収書があったことに気づきました。「📷 領収書を付ける」を押しましょう。',
                    targets=[click(sel('.gnu-sheet button:has-text("領収書を付ける")'), label='領収書を付ける', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='交通手段「定期券」、出発地「長町駅」、到着地「仙台駅」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[select(C_TRANS, '定期券', label='交通手段'), fill(C_FROM, '長町駅', label='出発地'), fill(C_TO, '仙台駅', label='到着地'),
                             click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='領収書つきの明細が入りました。')

chapter('cm-edit-cancel', '明細の編集をやめる', ['編集', 'キャンセル', 'やめる', '直さない'],
        seed='commute', prelude=READY, settle=4500,
        pages=[dict(say='明細の右の「⋯」を押しましょう。', targets=[click(ROW_MENU, label='⋯', wait=500)]),
               dict(say='「✏ 編集」を押しましょう。', targets=[click(sel('.gnu button:has-text("✏ 編集")'), label='編集', wait=800)]),
               dict(say='直さないことにしました。「キャンセル」を押しましょう。', targets=[click(sel('.gnu-sheet button:text-is("キャンセル")'), label='キャンセル', wait=800)])],
        done='編集をやめました。明細はそのままです。')

chapter('cm-delete', '入れた明細を消す', ['削除', '消す', '取り消し', '間違えた'],
        seed='commute', prelude=READY, settle=4500,
        pages=[dict(say='明細の右の「⋯」を押しましょう。', targets=[click(ROW_MENU, label='⋯', wait=500)]),
               dict(say='「🗑 削除」を押しましょう。', targets=[click(sel('.gnu button:has-text("🗑 削除")'), label='削除', wait=1500)])],
        done='明細を消しました。')

chapter('cm-submit-no', '申請の確認で「いいえ」を押す', ['申請', 'いいえ', 'やめる', 'まだ', '確認'],
        seed='commute', prelude=READY, settle=4500,
        pages=[dict(say='下の「申請する」を押しましょう。', targets=[click(SUBMIT_BAR, label='申請する', wait=800)]),
               dict(say='まだ入れる明細があったので、申請はやめます。「いいえ」を押しましょう。', targets=[click(btn('いいえ'), label='いいえ', wait=800)])],
        done='申請しないで、入力の画面に戻りました。明細は自動で保存されています。')

chapter('cm-back', '入力の画面から一覧に戻る', ['一覧に戻る', '戻る', '一覧'],
        seed='commute', prelude=READY, settle=4500,
        pages=[dict(say='左上の「← 一覧に戻る」を押しましょう。', targets=[click(btn_has('一覧に戻る'), label='一覧に戻る', wait=1500)])],
        done='一覧に戻りました。入れた明細は下書きとして残っています。')

chapter('cm-use-unused', 'まだ使っていない領収書を使う', ['使っていない領収書', '撮ってある', '戻す', '領収書', '選ぶ'],
        seed='commute', prelude=TO_NEW, ocr=OCR_PASS,
        intro='撮ったけれど明細に使っていない領収書は、シートの下に並びます。押すと、その領収書を使えます。',
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='「別の領収書にする」を押しましょう。', targets=[click(sel('.gnu-sheet button:has-text("別の領収書にする")'), label='別の領収書にする', wait=1000)]),
               dict(say='外した領収書は「まだ使っていない領収書」に並びました。やっぱりこの領収書を使うので、写真を押しましょう。',
                    targets=[click(vis('.gnu-sheet .gnu-o-unused button.gnu-th', 0), label='まだ使っていない領収書', wait=1500)])],
        done='まだ使っていない領収書を、この明細に使いました。')
