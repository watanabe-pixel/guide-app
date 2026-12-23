"""経費アプリ 現場社員経費コース(外勤社員・新しい入力画面)"""
from courses.ringi_lib import *
from courses.ringi_seed import seed_js  # noqa: F401
from courses import kintai_seed as K

COURSE = dict(id='ringi_genba', app='経費', title='経費アプリ 現場社員経費', sites=SITES, device='mobile',
              entry=sso(K.U_EMP), now='2026-12-10T09:00:00+09:00', chapters=[])
CH = COURSE['chapters']
PHOTO_NOTE = '体験では、写真を選んだことにして進みます。実際はカメラが開くので、領収書を撮ってください。'


def chapter(cid, title, keywords, pages, seed='base', prelude=None, intro='', done=None, entry=None, ocr=None, settle=None):
    c = dict(id=cid, title=title, keywords=keywords, seed=seed, prelude=prelude or [], pages=pages, intro=intro,
             done=done or 'この章はクリアです。')
    if settle: c['settle'] = settle
    if entry: c['entry'] = entry
    if ocr: c['ocr'] = ocr
    CH.append(c)


TO_NEW = [click(NEW_GENBA, wait=1500)]
# 前段: 通勤費(車のみ)を往復で1日分入れておく
ADD_COMMUTE = TO_NEW + [click(ADD, wait=600), fill(DATE, '2026-12-08'), fill(KM, '12'), fill(FROM, '自宅'), fill(TO, 'A現場'),
                        click(ROUND, wait=1800)]

chapter('g-portal', 'ポータルから経費精算を開く', ['ポータル', '経費', '経費・稟議管理', '開く', 'ログイン', '経費精算'],
        entry=KINTAI, prelude=login(),
        intro='経費精算は、勤怠アプリと同じ統合業務ポータルから開きます。',
        pages=[dict(say='統合業務ポータルです。「経費・稟議管理」を押しましょう。',
                    targets=[click(btn_has('経費・稟議管理'), label='経費・稟議管理', wait=3500)])],
        done='経費精算の一覧が開きました。ここから新しい精算を作ります。')

chapter('g-new', '新しい精算を始める', ['新規', '新しい', '精算', '始める', '締め', '締め日'],
        pages=[dict(say='「＋ 新規経費精算」を押しましょう。', targets=[click(NEW_GENBA, label='新規経費精算', wait=1500)])],
        done='精算の画面が開きました。上に締め月と締め日(例: 2026年12月 末日締め)が出ます。違うときは「締めを変える」で直します。')

chapter('g-commute', '通勤費(車のみ)を往復で入力する', ['通勤', '通勤費', '車', '自家用車', '往復', 'ガソリン', '距離', 'km'],
        prelude=TO_NEW,
        intro='自家用車で現場へ通った日は「通勤費(車のみ)」に入れます。金額は片道距離×25円で自動で出ます。',
        pages=[dict(say='「通勤費(車のみ)」が選ばれています。下の「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='日付「2026-12-08」、片道距離「12」、出発地「自宅」、到着地「A現場」を入力しましょう。',
                    targets=[fill(DATE, '2026-12-08', label='日付'), fill(KM, '12', label='片道距離'),
                             fill(FROM, '自宅', label='出発地'), fill(TO, 'A現場', label='到着地')]),
               dict(say='金額(12km×25円=¥300)が出ました。行きと帰りをまとめて入れるので「往復で追加」を押しましょう。',
                    targets=[click(ROUND, label='往復で追加', wait=1800)])],
        done='行き(自宅→A現場)と帰り(A現場→自宅)の2件が入りました。明細は自動で保存されます。')

chapter('g-receipt', '領収書を撮って業務中交通費を入力する', ['領収書', '撮影', 'カメラ', '写真', '駐車場', 'パーキング', '業務中交通費', 'OCR', '読み取り'],
        prelude=TO_NEW, ocr=[dict(date='2026/12/08', vendor='サンプルパーキング', amount=800, items='駐車場代')],
        intro='領収書があるときは、写真を撮ると日付と金額が自動で入ります。',
        pages=[dict(say='上の種類から「業務中交通費」を押しましょう。', targets=[click(tab('業務中交通費'), label='業務中交通費', wait=600)]),
               dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE,
                    targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='領収書から日付(12/08)と金額(¥800)が自動で入りました。交通手段で「駐車場」を選び、出発地「A現場」、到着地「A現場」と入力しましょう。',
                    note='自動で入った値は、領収書と見比べて違っていたら直してください。',
                    targets=[select(TRANSPORT, '駐車場', label='交通手段'), fill(FROM, 'A現場', label='出発地'), fill(TO, 'A現場', label='到着地')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='領収書つきの明細が入りました。')

chapter('g-noreceipt', '領収書なしで入力する(電車・バス)', ['領収書なし', '電車', 'バス', '交通費', '切符', 'IC'],
        prelude=TO_NEW + [click(tab('業務中交通費'), wait=600)],
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='電車やバスで領収書が無いときは「領収書なしで入力」を押します。押しましょう。',
                    targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='日付「2026-12-09」、金額「420」、交通手段「電車」、出発地「仙台駅」、到着地「長町駅」を入力しましょう。',
                    targets=[fill(DATE, '2026-12-09', label='日付'), fill(AMOUNT, '420', label='金額'), select(TRANSPORT, '電車', label='交通手段'),
                             fill(FROM, '仙台駅', label='出発地'), fill(TO, '長町駅', label='到着地')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='領収書なしの明細が入りました。')

chapter('g-car', '業務中の移動を自家用車で入力する', ['自家用車', '車', '業務中', '移動', '距離', 'km'],
        prelude=TO_NEW + [click(tab('業務中交通費'), wait=600)],
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='仕事中に自分の車で移動したときは「自家用車で入力」を押します。押しましょう。',
                    targets=[click(BY_CAR, label='自家用車で入力', wait=800)]),
               dict(say='日付「2026-12-09」、片道距離「8」、出発地「A現場」、到着地「B現場」を入力しましょう。',
                    targets=[fill(DATE, '2026-12-09', label='日付'), fill(KM, '8', label='片道距離'),
                             fill(FROM, 'A現場', label='出発地'), fill(TO, 'B現場', label='到着地')]),
               dict(say='片道だけなので「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='自家用車の移動が入りました(8km×25円=¥200)。')

chapter('g-misc', '雑費を入力する', ['雑費', '郵便', '宅急便', '講習', '健診', 'その他', '領収書'],
        prelude=TO_NEW, ocr=[dict(date='2026/12/07', vendor='サンプル郵便局', amount=520, items='郵便代')],
        pages=[dict(say='上の種類を横にずらして「雑費」を押しましょう。', targets=[click(tab('雑費'), label='雑費', wait=600)]),
               dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='日付と金額が入りました。内容で「郵便代」を選び、備考に「書類の郵送」と入力しましょう。',
                    targets=[select(CONTENT, '郵便代', label='内容'), fill(NOTE_IN, '書類の郵送', label='備考')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='雑費が入りました。')

ROW_MENU = js("() => document.querySelectorAll('.gnu button.gnu-mn')[0]")
chapter('g-edit', '入れた明細を直す', ['修正', '直す', '編集', '間違えた', '変更'],
        prelude=ADD_COMMUTE, settle=4500,
        pages=[dict(say='1行目の距離を直します。行の右の「⋯」を押しましょう。', targets=[click(ROW_MENU, label='⋯', wait=500)]),
               dict(say='「✏ 編集」を押しましょう。', targets=[click(sel('.gnu button:has-text("✏ 編集")'), label='編集', wait=800)]),
               dict(say='片道距離を「15」に直して、「上書き保存」を押しましょう。',
                    targets=[fill(KM, '15', label='片道距離'), click(OVERWRITE, label='上書き保存', wait=1800)])],
        done='明細を直せました。')

chapter('g-delete', '入れた明細を消す', ['削除', '消す', '取り消し', '間違えた'],
        prelude=ADD_COMMUTE, settle=4500,
        pages=[dict(say='1行目を消します。行の右の「⋯」を押しましょう。', targets=[click(ROW_MENU, label='⋯', wait=500)]),
               dict(say='「🗑 削除」を押しましょう。', targets=[click(sel('.gnu button:has-text("🗑 削除")'), label='削除', wait=1500)])],
        done='明細を消しました。')

chapter('g-submit', '精算を申請する', ['申請', '提出', '送る', '締め', '承認'],
        prelude=ADD_COMMUTE, settle=4500,
        intro='その締め日の明細がすべて入ったら申請します。申請ボタンは締め日ごとに1回だけ押します。',
        pages=[dict(say='明細を確かめて、下の「申請する」を押しましょう。', targets=[click(SUBMIT_BAR, label='申請する', wait=800)]),
               dict(say='確認が出ました。「はい」を押しましょう。', targets=[click(YES, label='はい', wait=4000)])],
        done='申請できました。一覧に「承認待ち」で出ます。承認者が承認すると「承認済み」になります。')

chapter('g-reject', '差戻しされた精算を直して出し直す', ['差戻し', '差し戻し', '再申請', '出し直し', '修正', '否認'],
        seed='st_rej_genba',
        pages=[dict(say='一覧に「差戻し」の精算があります。精算NO.「G26-12-99-0001」を押して開きましょう。',
                    targets=[click(sel('span:text-is("G26-12-99-0001")'), label='G26-12-99-0001', wait=2000)]),
               dict(say='差戻しの理由(金額を確認してください)が出ています。下の「再編集して再申請する」を押しましょう。',
                    targets=[click(btn_has('再編集して再申請する'), label='再編集して再申請する', wait=2000)]),
               dict(say='1行目(自宅〜A現場)の「✏編集」を押しましょう。', targets=[click(vis('button:has-text("✏編集")', 0), label='✏編集', wait=800)]),
               dict(say='片道距離を「10」に直して、「✅ 上書き保存」を押しましょう。',
                    targets=[fill(vis('input[placeholder=km]', 0), '10', label='片道距離'), click(vis('button:has-text("上書き保存")'), label='上書き保存', wait=1500)]),
               dict(say='「再申請する」を押しましょう。', targets=[click(vis('button:has-text("再申請する")'), label='再申請する', wait=4000)])],
        done='直した内容で出し直しました。もう一度、承認者の承認を待ちます。')

GUIDE_BTN = sel('button.gnu-guide.gnu-m')
chapter('g-guide', 'どの経費か迷ったら(品目から選ぶ)', ['迷ったら', 'どの経費', '種類', 'わからない', 'ガイド', '品目', 'タブ', '駐車場'],
        prelude=TO_NEW,
        intro='どの種類に入れればいいか分からないときは「どの経費か迷ったら?」で、使ったものから入れる場所を調べられます。',
        pages=[dict(say='駐車場代をどこに入れるか調べます。「❓ どの経費か迷ったら?」を押しましょう。', targets=[click(GUIDE_BTN, label='どの経費か迷ったら', wait=600)]),
               dict(say='使ったものを選びます。「駐車場代」を押しましょう。', targets=[click(sel('div:text-is("駐車場代")'), label='駐車場代', wait=500)]),
               dict(say='どこで使ったかを選びます。現場から移動した先で使ったので「1. 業務中に使った(移動先)」を押しましょう。',
                    targets=[click(sel('div:text-is("1. 業務中に使った(移動先)")'), label='業務中に使った', wait=500)]),
               dict(say='「業務中交通費」タブに入れると分かりました。「業務中交通費タブを開く」を押しましょう。',
                    targets=[click(btn_has('業務中交通費タブを開く'), label='業務中交通費タブを開く', wait=900)])],
        done='「業務中交通費」が選ばれた状態になりました。このまま「＋ 明細を追加」で入力します。')


# ---- ここから: ボタン・チェックを全部練習するための章 ----
def upload_file(target, **kw):
    """「📁 写真・PDFから選ぶ」(カメラではなく、写真やPDFのファイルを選ぶ)"""
    return dict(target, type='upload', input='.gnu-sheet label.gnu-o-file input[type=file] >> nth=0', file=RECEIPT, **kw)


FILE_PICK = sel('.gnu-sheet label.gnu-o-file')
SHEET_X = sel('.gnu-sheet button.gnu-x')
CONTINUE = sel('.gnu-sheet button.gnu-m:text-is("続けて追加")')
OCR_PARK = [dict(date='2026/12/08', vendor='サンプルパーキング', amount=800, items='駐車場代')]
TO_BIZ = TO_NEW + [click(tab('業務中交通費'), wait=600)]

chapter('g-filter', '一覧を状態でしぼり込む', ['しぼり込み', '絞り込み', 'フィルター', '下書き', '承認待ち', '承認済み', '差戻し', 'すべて', '一覧'],
        seed='st_rej_genba',
        intro='一覧の上のボタンで、状態ごとに精算をしぼり込めます。',
        pages=[dict(say='「下書き」を押すと、まだ申請していない精算だけが出ます。押しましょう。', targets=[click(btn('下書き'), label='下書き', wait=800)]),
               dict(say='「承認待ち」を押すと、申請して承認を待っている精算だけが出ます。押しましょう。', targets=[click(btn('承認待ち'), label='承認待ち', wait=800)]),
               dict(say='「承認済み」を押すと、承認が終わった精算だけが出ます。押しましょう。', targets=[click(btn('承認済み'), label='承認済み', wait=800)]),
               dict(say='「差戻し」を押すと、差戻しされて直す必要がある精算だけが出ます。押しましょう。', targets=[click(btn('差戻し'), label='差戻し', wait=800)]),
               dict(say='「すべて」を押すと、全部の精算が出る状態に戻ります。押しましょう。', targets=[click(btn('すべて'), label='すべて', wait=800)])],
        done='一覧のしぼり込みができました。')

chapter('g-more', '1年より前の精算を見る', ['もっと前', '過去', '昔', '去年', '1年', '履歴', '一覧'],
        seed='st_rej_genba',
        pages=[dict(say='一覧には直近1年の精算が出ます。もっと前の精算を見るときは、一覧の一番下の「🔄 もっと前のデータを見る」を押します。押しましょう。',
                    targets=[click(btn_has('もっと前のデータを見る'), label='もっと前のデータを見る', wait=1500)])],
        done='1年分さかのぼって一覧に出るようになりました。押すたびに1年ずつさかのぼります。')

chapter('g-period', '締め日を変える', ['締め', '締め日', '締め月', '変える', '15日締め', '末日締め', '期間'],
        prelude=TO_NEW,
        intro='精算の画面を開くと、自分の締め日が選ばれています。別の締め日の精算を作るときは「締めを変える」で選び直します。',
        pages=[dict(say='上の締めの表示の横にある「締めを変える」を押しましょう。', targets=[click(btn('締めを変える'), label='締めを変える', wait=600)]),
               dict(say='締め日を「15日締め」に変えましょう。', targets=[select(sel('select[aria-label="締め日"]'), '締め日：15日締め', label='締め日', wait=1500)]),
               dict(say='締めの表示が「15日締め」に変わりました。「閉じる」を押しましょう。', targets=[click(btn('閉じる'), label='閉じる', wait=600)])],
        done='15日締めの精算に切り替わりました。')

chapter('g-commute-other', '通勤費(車以外)を領収書で入力する', ['通勤費', '車以外', '定期券', '電車', 'バス', '通勤', '領収書'],
        prelude=TO_NEW, ocr=[dict(date='2026/12/01', vendor='サンプル鉄道', amount=9800, items='通勤定期券')],
        intro='電車やバスで通っている人の定期券などは「通勤費(車以外)」に入れます。領収書が必要です。',
        pages=[dict(say='上の種類から「通勤費(車以外)」を押しましょう。', targets=[click(tab('通勤費(車以外)'), label='通勤費(車以外)', wait=600)]),
               dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='日付と金額(¥9,800)が入りました。交通手段で「定期券」を選び、出発地「長町駅」、到着地「仙台駅」と入力しましょう。',
                    targets=[select(TRANSPORT, '定期券', label='交通手段'), fill(FROM, '長町駅', label='出発地'), fill(TO, '仙台駅', label='到着地')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='通勤費(車以外)の明細が入りました。')

chapter('g-homevisit', '帰省費を入力する', ['帰省', '帰省費', '新幹線', '実家', '帰る'],
        prelude=TO_NEW,
        pages=[dict(say='上の種類から「帰省費」を押しましょう。', targets=[click(tab('帰省費'), label='帰省費', wait=600)]),
               dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='きっぷの領収書が無いので「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='日付「2026-12-05」、金額「11410」、交通手段「新幹線」、出発地「仙台駅」、到着地「東京駅」を入力しましょう。',
                    note='新幹線などは片道ずつ入力します。',
                    targets=[fill(DATE, '2026-12-05', label='日付'), fill(AMOUNT, '11410', label='金額'), select(TRANSPORT, '新幹線', label='交通手段'),
                             fill(FROM, '仙台駅', label='出発地'), fill(TO, '東京駅', label='到着地')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='帰省費の明細が入りました。')

chapter('g-trip', '出張費を入力する', ['出張', '出張費', '業確', '乗込', '引上', '内容'],
        prelude=TO_NEW,
        pages=[dict(say='上の種類から「出張費」を押しましょう。', targets=[click(tab('出張費'), label='出張費', wait=600)]),
               dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='日付「2026-12-07」、金額「1980」、交通手段「電車」、出発地「仙台駅」、到着地「石巻駅」を入力しましょう。',
                    targets=[fill(DATE, '2026-12-07', label='日付'), fill(AMOUNT, '1980', label='金額'), select(TRANSPORT, '電車', label='交通手段'),
                             fill(FROM, '仙台駅', label='出発地'), fill(TO, '石巻駅', label='到着地')]),
               dict(say='内容で「乗込」を選んで、「追加して閉じる」を押しましょう。',
                    targets=[select(CONTENT, '乗込', label='内容'), click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='出張費の明細が入りました。')

chapter('g-continue', '続けて何件も入力する', ['続けて追加', '続けて', '何件', '複数', 'まとめて', '連続'],
        prelude=TO_NEW,
        intro='「続けて追加」を押すと、入力シートを閉じずに次の明細を入れられます。',
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='日付「2026-12-08」、片道距離「12」、出発地「自宅」、到着地「A現場」を入力して、「続けて追加」を押しましょう。',
                    targets=[fill(DATE, '2026-12-08', label='日付'), fill(KM, '12', label='片道距離'), fill(FROM, '自宅', label='出発地'),
                             fill(TO, 'A現場', label='到着地'), click(CONTINUE, label='続けて追加', wait=1200)]),
               dict(say='1件入って、シートは開いたままです。片道距離「5」、到着地「B現場」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[fill(KM, '5', label='片道距離'), fill(TO, 'B現場', label='到着地'), click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='2件続けて入力できました。')

chapter('g-dayadd', '同じ日の明細を続けて入れる', ['この日に続けて追加', '同じ日', '続けて', '追加', '移動'],
        prelude=ADD_COMMUTE, settle=4500,
        pages=[dict(say='12月8日の明細の下にある「＋ この日に続けて追加」を押しましょう。',
                    targets=[click(vis('button.gnu-add', 0), label='＋ この日に続けて追加', wait=800)]),
               dict(say='日付と出発地が入った状態で開きます。片道距離「6」、到着地「B現場」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[fill(KM, '6', label='片道距離'), fill(TO, 'B現場', label='到着地'), click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='同じ日の明細が増えました。')

chapter('g-close', '入力シートを閉じる', ['閉じる', '✕', 'やめる', 'シート', 'キャンセル'],
        prelude=TO_NEW,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='入れないで閉じるときは、シートの右上の「✕」を押します。押しましょう。', targets=[click(SHEET_X, label='✕', wait=600)])],
        done='入力シートが閉じました。')

chapter('g-file', '保存してある写真・PDFの領収書を使う', ['写真', 'PDF', 'ファイル', 'アルバム', '選ぶ', '領収書'],
        prelude=TO_BIZ, ocr=OCR_PARK,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='先に撮ってスマホに入っている写真や、PDFの領収書を使うときは「📁 写真・PDFから選ぶ」を押します。押しましょう。',
                    note='体験では、写真を選んだことにして進みます。',
                    targets=[upload_file(FILE_PICK, label='写真・PDFから選ぶ', wait=3000)]),
               dict(say='日付と金額が入りました。交通手段「駐車場」、出発地「A現場」、到着地「A現場」を入力しましょう。',
                    targets=[select(TRANSPORT, '駐車場', label='交通手段'), fill(FROM, 'A現場', label='出発地'), fill(TO, 'A現場', label='到着地')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='写真から選んだ領収書で明細が入りました。')

RN_AMOUNT = js("() => [...document.querySelectorAll('label')].find(l => l.textContent.trim() === '金額(円)')?.parentElement.querySelector('input')")
chapter('g-ocrfix', '読み取った内容を直す', ['読み取り', 'OCR', '直す', '間違い', '金額', '修正', '領収書'],
        prelude=TO_BIZ, ocr=OCR_PARK,
        intro='領収書の読み取りが間違っていたときは「読み取り内容を直す」で直します。領収書のファイル名も付け直されます。',
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='金額が¥800と読み取られましたが、本当は¥700です。「✏ 読み取り内容を直す」を押しましょう。',
                    targets=[click(sel('.gnu-sheet button:has-text("読み取り内容を直す")'), label='読み取り内容を直す', wait=800)]),
               dict(say='金額(円)を「700」に直して、「確定して保存」を押しましょう。',
                    note='直さずに閉じるときは「キャンセル」を押します。',
                    targets=[fill(RN_AMOUNT, '700', label='金額(円)'), click(btn_has('確定して保存'), label='確定して保存', wait=1800)]),
               dict(say='領収書の内容(¥700)が直りました。下の金額の欄も「700」に直し、交通手段「駐車場」、出発地「A現場」、到着地「A現場」を入力しましょう。',
                    targets=[fill(AMOUNT, '700', label='金額'), select(TRANSPORT, '駐車場', label='交通手段'), fill(FROM, 'A現場', label='出発地'), fill(TO, 'A現場', label='到着地')]),
               dict(say='「追加して閉じる」を押しましょう。', targets=[click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='読み取った内容を直して、明細を入れました。')

chapter('g-unlink', '紐づけた領収書を取り替える', ['別の領収書', '取り替え', '間違えた', '撮り直し', '領収書', '削除'],
        prelude=TO_BIZ, ocr=OCR_PARK + [dict(date='2026/12/09', vendor='サンプルパーキング', amount=600, items='駐車場代')],
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='違う日の領収書を撮ってしまいました。「別の領収書にする」を押しましょう。',
                    targets=[click(sel('.gnu-sheet button:has-text("別の領収書にする")'), label='別の領収書にする', wait=1000)]),
               dict(say='さっきの領収書は「まだ使っていない領収書」に移りました。いらないので、右上の「✕」を押して消しましょう。',
                    note='確認が出たら「OK」を押します。あとで別の明細に使うときは、消さずに残しておきます。',
                    targets=[click(vis('.gnu-sheet button.gnu-tb-x', 0), label='✕', wait=1500)]),
               dict(say='正しい領収書を撮り直します。「領収書を撮る」を押しましょう。', note=PHOTO_NOTE,
                    targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)])],
        done='正しい領収書(12/09 ¥600)に取り替えました。このあと交通手段などを入れて追加します。')

chapter('g-attach', '領収書なしで入れたあとで領収書を付ける', ['領収書を付ける', 'あとから', '後で', '領収書', '付け忘れ'],
        prelude=TO_BIZ, ocr=OCR_PARK,
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書なしで入力」を押しましょう。', targets=[click(NO_RECEIPT, label='領収書なしで入力', wait=800)]),
               dict(say='入力の途中で、領収書があったことに気づきました。「📷 領収書を付ける」を押しましょう。',
                    targets=[click(sel('.gnu-sheet button:has-text("領収書を付ける")'), label='領収書を付ける', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='領収書が付きました。交通手段「駐車場」、出発地「A現場」、到着地「A現場」を入力して、「追加して閉じる」を押しましょう。',
                    targets=[select(TRANSPORT, '駐車場', label='交通手段'), fill(FROM, 'A現場', label='出発地'), fill(TO, 'A現場', label='到着地'),
                             click(ADD_CLOSE, label='追加して閉じる', wait=1800)])],
        done='領収書つきの明細が入りました。')

chapter('g-edit-cancel', '明細の編集をやめる', ['編集', 'キャンセル', 'やめる', '直さない'],
        prelude=ADD_COMMUTE, settle=4500,
        pages=[dict(say='1行目の右の「⋯」を押しましょう。', targets=[click(ROW_MENU, label='⋯', wait=500)]),
               dict(say='「✏ 編集」を押しましょう。', targets=[click(sel('.gnu button:has-text("✏ 編集")'), label='編集', wait=800)]),
               dict(say='直さないことにしました。「キャンセル」を押しましょう。', targets=[click(sel('.gnu-sheet button:text-is("キャンセル")'), label='キャンセル', wait=800)])],
        done='編集をやめました。明細はそのままです。')

chapter('g-submit-no', '申請の確認で「いいえ」を押す', ['申請', 'いいえ', 'やめる', 'まだ', '確認'],
        prelude=ADD_COMMUTE, settle=4500,
        pages=[dict(say='下の「申請する」を押しましょう。', targets=[click(SUBMIT_BAR, label='申請する', wait=800)]),
               dict(say='まだ入れる明細があったので、申請はやめます。「いいえ」を押しましょう。', targets=[click(btn('いいえ'), label='いいえ', wait=800)])],
        done='申請しないで、入力の画面に戻りました。明細は自動で保存されています。')

chapter('g-back', '入力の画面から一覧に戻る', ['一覧に戻る', '戻る', '一覧'],
        prelude=ADD_COMMUTE, settle=4500,
        pages=[dict(say='左上の「← 一覧に戻る」を押しましょう。', targets=[click(btn_has('一覧に戻る'), label='一覧に戻る', wait=1500)])],
        done='一覧に戻りました。入れた明細は下書きとして残っています。')

# ---- 差戻しされた精算の再編集の画面 ----
REJ_OPEN = [click(sel('span:text-is("G26-12-99-0001")'), wait=2000)]
REJ_EDIT = REJ_OPEN + [click(btn_has('再編集して再申請する'), wait=2000)]

chapter('g-rej-tabs', '差戻しされた精算の中身を種類ごとに見る', ['差戻し', '種類', '中身', 'タブ', '確認'],
        seed='st_rej_genba', prelude=REJ_OPEN,
        pages=[dict(say='種類のボタンを押すと、その種類の明細が出ます。「業務中交通費 (0)」を押しましょう。',
                    targets=[click(vis('button:has-text("業務中交通費 (")'), label='業務中交通費', wait=800)]),
               dict(say='業務中交通費は0件でした。「通勤費(車のみ) (2)」を押しましょう。',
                    targets=[click(vis('button:has-text("通勤費(車のみ) (")'), label='通勤費(車のみ)', wait=800)]),
               dict(say='一覧に戻るときは、左上の「← 一覧に戻る」を押します。押しましょう。',
                    targets=[click(btn_has('一覧に戻る'), label='一覧に戻る', wait=1500)])],
        done='一覧に戻りました。')

chapter('g-rej-add', '差戻しされた精算に明細を足す', ['差戻し', '追加', '足りない', '入れ忘れ', '再申請'],
        seed='st_rej_genba', prelude=REJ_EDIT,
        pages=[dict(say='入れ忘れていた12月9日の通勤費を足します。下の「＋ 新規行を追加」の欄に、日付「2026-12-09」、片道距離「12」、出発地「自宅」、到着地「A現場」を入力しましょう。',
                    targets=[fill(vis('input[type=date]', 0), '2026-12-09', label='日付'), fill(vis('input[placeholder=km]', 0), '12', label='片道距離'),
                             fill(vis('input[placeholder=出発地]', 0), '自宅', label='出発地'), fill(vis('input[placeholder=到着地]', 0), 'A現場', label='到着地')]),
               dict(say='「追加」を押しましょう。', targets=[click(vis('button:text-is("追加")'), label='追加', wait=1200)]),
               dict(say='「再申請する」を押しましょう。', targets=[click(vis('button:has-text("再申請する")'), label='再申請する', wait=4000)])],
        done='明細を足して出し直しました。')

chapter('g-rej-misc', '差戻しされた精算に別の種類の明細を足す', ['差戻し', '雑費', '種類', '追加', '再申請'],
        seed='st_rej_genba', prelude=REJ_EDIT,
        pages=[dict(say='雑費を足します。種類のボタンの「雑費 (0)」を押しましょう。', targets=[click(vis('button:has-text("雑費 (0)")'), label='雑費', wait=800)]),
               dict(say='日付「2026-12-09」、金額「500」、内容「郵便代」、領収書「なし」、備考「書類の郵送」を入力しましょう。',
                    targets=[fill(vis('input[type=date]', 0), '2026-12-09', label='日付'), fill(vis('input[placeholder="¥"]', 0), '500', label='金額'),
                             select(vis('select:has(option:text-is("郵便代"))', 0), '郵便代', label='内容'),
                             select(vis('select:has(option:text-is("なし"))', 0), 'なし', label='領収書'),
                             fill(vis('input[placeholder="内容を入力してください"]', 0), '書類の郵送', label='備考')]),
               dict(say='「追加」を押しましょう。', targets=[click(vis('button:text-is("追加")'), label='追加', wait=1200)]),
               dict(say='「再申請する」を押しましょう。', targets=[click(vis('button:has-text("再申請する")'), label='再申請する', wait=4000)])],
        done='雑費を足して出し直しました。')

chapter('g-rej-del', '差戻しされた精算の明細を消す', ['差戻し', '削除', '消す', '再申請'],
        seed='st_rej_genba', prelude=REJ_EDIT,
        pages=[dict(say='2行目の明細はいらないので消します。2行目の「削除」を押しましょう。',
                    targets=[click(vis('button:text-is("削除")', 1), label='削除', wait=1200)]),
               dict(say='「再申請する」を押しましょう。', targets=[click(vis('button:has-text("再申請する")'), label='再申請する', wait=4000)])],
        done='明細を消して出し直しました。')

chapter('g-rej-save', '差戻しされた精算を直して一時保存する', ['差戻し', '一時保存', '保存', 'あとで', '途中'],
        seed='st_rej_genba', prelude=REJ_EDIT,
        pages=[dict(say='1行目の「✏編集」を押しましょう。', targets=[click(vis('button:has-text("✏編集")', 0), label='✏編集', wait=800)]),
               dict(say='片道距離を「10」に直して、「✅ 上書き保存」を押しましょう。',
                    targets=[fill(vis('input[placeholder=km]', 0), '10', label='片道距離'), click(vis('button:has-text("上書き保存")'), label='上書き保存', wait=1500)]),
               dict(say='続きはあとでするので、下の「💾 一時保存」を押しましょう。', targets=[click(vis('button:has-text("一時保存")'), label='一時保存', wait=2000)])],
        done='直した内容を保存しました。続きは一覧から開いて再申請します。')

chapter('g-rej-quit', '差戻しされた精算の編集をやめる', ['差戻し', '編集をやめる', 'やめる', '下書き'],
        seed='st_rej_genba', prelude=REJ_EDIT,
        pages=[dict(say='編集をやめるときは、下の「編集をやめる（下書き保持）」を押します。押しましょう。',
                    targets=[click(vis('button:has-text("編集をやめる")'), label='編集をやめる', wait=1500)])],
        done='編集をやめました。精算は下書きとして残り、あとで直して再申請できます。')

chapter('g-rej-period', '差戻しされた精算の締め日を変える', ['差戻し', '締め日', '締め月', '変える', '間違い'],
        seed='st_rej_genba', prelude=REJ_EDIT,
        intro='締め日を間違えて申請していたときは、再編集の画面で締め月・締め日を変えられます。精算NO.も変わります。',
        pages=[dict(say='一番上の「締め日 (変更可)」を「15日締め」に変えましょう。',
                    targets=[select(vis('select:has(option:text-is("15日締め"))', 0), '15日締め', label='締め日', wait=1500)]),
               dict(say='締め期間が変わりました。「再申請する」を押しましょう。', targets=[click(vis('button:has-text("再申請する")'), label='再申請する', wait=4000)])],
        done='締め日を変えて出し直しました。')

chapter('g-use-unused', 'まだ使っていない領収書を使う', ['使っていない領収書', '撮ってある', '戻す', '領収書', '選ぶ'],
        prelude=TO_BIZ, ocr=OCR_PARK,
        intro='撮ったけれど明細に使っていない領収書は、シートの下に並びます。押すと、その領収書を使えます。',
        pages=[dict(say='「＋ 明細を追加」を押しましょう。', targets=[click(ADD, label='＋ 明細を追加', wait=800)]),
               dict(say='「領収書を撮る」を押しましょう。', note=PHOTO_NOTE, targets=[upload(TAKE_PHOTO, label='領収書を撮る', wait=3000)]),
               dict(say='「別の領収書にする」を押しましょう。', targets=[click(sel('.gnu-sheet button:has-text("別の領収書にする")'), label='別の領収書にする', wait=1000)]),
               dict(say='外した領収書は「まだ使っていない領収書」に並びました。やっぱりこの領収書を使うので、写真を押しましょう。',
                    targets=[click(vis('.gnu-sheet .gnu-o-unused button.gnu-th', 0), label='まだ使っていない領収書', wait=1500)])],
        done='まだ使っていない領収書を、この明細に使いました。')
