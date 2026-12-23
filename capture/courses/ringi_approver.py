"""経費アプリ 承認者コース(PC画面)を4つ作る共通の部品"""
from courses.ringi_lib import *
from courses import ringi_seed


def build(course_id, title, uid, no, kind, intro_item, check_say, extra_note=None):
    COURSE = dict(id=course_id, app='経費', title=title, sites=SITES, device='pc', entry=sso(uid),
                  now='2026-12-10T09:00:00+09:00', chapters=[])
    chapter = make_chapter(COURSE['chapters'])
    seed = 'apv_' + kind
    APPROVE_SEC = sel('button:has-text("承認") >> nth=0')
    LIST = btn_has('承認待ち一覧')
    ROW = sel('tr:has-text("承認待ち") button:has-text("確認")')
    TO_LIST = [click(APPROVE_SEC, wait=800), click(LIST, wait=1500)]
    TO_DETAIL = TO_LIST + [click(ROW, wait=2000)]

    chapter(f'{course_id}-open', 'ポータルから承認待ち一覧を開く', ['ポータル', '承認', '承認待ち', '一覧', '開く', 'PC'],
            seed=seed, entry=KINTAI, prelude=login(no),
            intro='承認はPCの画面で行います。経費・稟議管理を開いて、左のメニューの「承認」から始めます。',
            pages=[dict(say='統合業務ポータルで「経費・稟議管理」を押しましょう。', targets=[click(btn_has('経費・稟議管理'), label='経費・稟議管理', wait=3500)]),
                   dict(say='左のメニューの「✅ 承認」を押しましょう。', targets=[click(APPROVE_SEC, label='承認', wait=800)]),
                   dict(say='「承認待ち一覧」を押しましょう。', targets=[click(LIST, label='承認待ち一覧', wait=1500)])],
            done=f'承認待ちの{intro_item}が並んでいます。')

    chapter(f'{course_id}-detail', '申請の中身を確かめる', ['確認', '中身', '詳細', '明細', '領収書', '開く'],
            seed=seed, prelude=TO_LIST,
            pages=[dict(say=f'一覧の「承認待ち」の{intro_item}の右にある「確認」を押して開きましょう。', targets=[click(ROW, label='確認', wait=2000)])],
            done=check_say)

    chapter(f'{course_id}-approve', '承認する', ['承認', 'OK', '許可', '承認する'],
            seed=seed, prelude=TO_DETAIL,
            pages=[dict(say='内容を確かめて、問題がなければ下の「承認する」を押しましょう。コメントは空でもかまいません。', note=extra_note,
                        targets=[click(sel('main button:has-text("承認する"), button:has-text("承認する")'), label='承認する', wait=4000)])],
            done='承認しました。申請者の一覧で「承認済み」になります。')

    chapter(f'{course_id}-reject', '差戻しする', ['差戻し', '差し戻し', '否認', '却下', 'NG', '修正依頼'],
            seed=seed, prelude=TO_DETAIL,
            pages=[dict(say='直してほしいところがあるときは差戻しします。コメント欄に「金額を確認してください」と入力しましょう。',
                        targets=[fill(sel('textarea'), '金額を確認してください', label='コメント')]),
                   dict(say='「差戻し」を押しましょう。', note='差戻しのときはコメントが必須です。申請者の画面に理由が出ます。',
                        targets=[click(sel('button:has-text("差戻し") >> nth=0'), label='差戻し', wait=3500)])],
            done='差戻しました。申請者が直して、もう一度申請します。')

    # ---- ここから: ボタン・チェックを全部練習するための章(4つの承認者コースで共通) ----
    only = {'genba': '現場経費のみ', 'kobarai': '小払いのみ', 'ringi': '稟議のみ', 'commute': '内勤通勤費のみ'}[kind]
    applicant = '仙台 太郎' if kind == 'genba' else '長町 一郎'
    chapter(f'{course_id}-filter', '承認待ち一覧を種類でしぼり込む', ['しぼり込み', '絞り込み', 'フィルター', '種類', only, '差戻し済み', 'すべて'],
            seed=seed, prelude=TO_LIST,
            intro='一覧の上のボタンで、申請の種類や状態でしぼり込めます。',
            pages=[dict(say=f'「{only}」を押すと、{intro_item}だけが出ます。押しましょう。', targets=[click(btn(only), label=only, wait=800)]),
                   dict(say='「差戻し済み」を押すと、自分が差戻した申請が出ます。押しましょう。', targets=[click(btn('差戻し済み'), label='差戻し済み', wait=800)]),
                   dict(say='「すべて」を押すと、全部の種類が出る状態に戻ります。押しましょう。', targets=[click(btn('すべて'), label='すべて', wait=800)])],
            done='一覧のしぼり込みができました。')

    chapter(f'{course_id}-search', '承認待ち一覧を検索する', ['検索', '探す', '番号', '申請者', '件名', '名前'],
            seed=seed, prelude=TO_LIST,
            pages=[dict(say=f'一覧の上の検索の欄に、申請者の名前「{applicant.split()[0]}」を入力しましょう。',
                        note='番号や件名でも探せます。',
                        targets=[fill(sel('input[placeholder*="番号・申請者名・件名で検索"]'), applicant.split()[0], label='検索', wait=800)])],
            done=f'{applicant}さんの申請だけが出ました。')

    chapter(f'{course_id}-width', '画面の横幅を変える', ['横幅', '横長', '標準', '広く', '見やすく', '画面'],
            seed=seed, prelude=TO_DETAIL,
            intro='大きいモニターでは「横長」にすると、表を広く表示できます。',
            pages=[dict(say='左下の「画面の横幅」の「横長」を押しましょう。', targets=[click(btn('横長'), label='横長', wait=1000)]),
                   dict(say='画面が横に広がりました。元に戻すときは「標準」を押します。押しましょう。', targets=[click(btn('標準'), label='標準', wait=1000)])],
            done='画面の横幅を元に戻しました。')

    chapter(f'{course_id}-back', '申請の画面から一覧に戻る', ['一覧に戻る', '戻る', '一覧'],
            seed=seed, prelude=TO_DETAIL,
            pages=[dict(say='承認も差戻しもしないで一覧に戻るときは、左上の「← 一覧に戻る」を押します。押しましょう。',
                        targets=[click(btn_has('一覧に戻る'), label='一覧に戻る', wait=1500)])],
            done='承認待ち一覧に戻りました。申請は承認待ちのままです。')

    chapter(f'{course_id}-logout', 'ログアウトする', ['ログアウト', '終了', 'サインアウト'],
            seed=seed, prelude=TO_LIST,
            pages=[dict(say='左下の「🚪 ログアウト」を押しましょう。', targets=[click(btn_has('ログアウト'), label='ログアウト', wait=1500)])],
            done='ログアウトしました。')
    if kind in ('kobarai', 'commute'):
        REEDIT = btn_has('承認者として内容を再編集する')
        TO_EDIT = TO_DETAIL + [click(REEDIT, wait=2000)]
        REEDIT_NOTE = '確認が出たら「OK」を押します。'
        AMT = '380' if kind == 'kobarai' else '250'
        if kind == 'kobarai':
            SAVE_PAGE = dict(say=f'直した内容をメモ欄に書いておきます。「金額を{AMT}円に修正」と入力して、「✅ 保存して終了」を押しましょう。',
                             targets=[fill(vis('textarea', 0), f'金額を{AMT}円に修正', label='メモ'), click(btn_has('保存して終了'), label='保存して終了', wait=2500)])
        else:
            SAVE_PAGE = dict(say='「✅ 保存して終了」を押しましょう。', targets=[click(btn_has('保存して終了'), label='保存して終了', wait=2500)])
        chapter(f'{course_id}-reedit', '承認者が内容を直してから承認する', ['再編集', '修正', '直す', '承認者が直す', '保存して終了', '編集'],
                seed=seed, prelude=TO_DETAIL,
                intro='少しの間違いなら、差戻さずに承認者が直してから承認できます。',
                pages=[dict(say='「✏️ 承認者として内容を再編集する」を押しましょう。', note=REEDIT_NOTE, targets=[click(REEDIT, label='再編集', wait=2000)]),
                       dict(say='明細の「✏編集」を押しましょう。', targets=[click(vis('button:has-text("✏編集")', 0), label='✏編集', wait=1000)]),
                       dict(say=f'金額を「{AMT}」に直して、「✅ 上書き保存」を押しましょう。',
                            targets=[fill(vis('input[placeholder="¥"]', 0), AMT, label='金額'), click(vis('button:has-text("上書き保存")'), label='上書き保存', wait=1500)]),
                       SAVE_PAGE,
                       dict(say='確認の画面に戻りました。直した内容で「✅ 承認する」を押しましょう。', targets=[click(btn_has('承認する'), label='承認する', wait=4000)])],
                done='直した内容で承認しました。')
        if kind == 'kobarai':
            ADD_FIELDS = [fill(vis('input[type=date]', 0), '2026-12-03', label='日付'), select(vis('select:has(option:text-is("タクシー"))', 0), '電車', label='交通手段'),
                          fill(vis('input[placeholder="○○→○○"]', 0), '長町駅→仙台駅', label='訪問先'), fill(vis('input[placeholder="¥"]', 0), '360', label='金額'),
                          select(vis('select:has(option:text-is("なし"))', 0), 'なし', label='領収書')]
            ADD_SAY = '帰りの電車代が抜けていました。下の入力欄に、日付「2026-12-03」、交通手段「電車」、訪問先「長町駅→仙台駅」、金額「360」、領収書「なし」を入れましょう。'
            DEL = vis('td button:text-is("✕")', 0)
            BACK = btn_has('← 戻る')
        else:
            ADD_FIELDS = [fill(vis('input[type=date]', 0), '2026-12-07', label='日付'), select(vis('select:has(option:text-is("定期券"))', 0), 'バス', label='交通手段'),
                          fill(vis('input[placeholder="¥"]', 0), '230', label='金額'), fill(vis('input[placeholder="出発地"]', 0), '長町駅', label='出発地'),
                          fill(vis('input[placeholder="到着地"]', 0), '自宅', label='到着地'), select(vis('select:has(option:text-is("なし"))', 0), 'なし', label='領収書')]
            ADD_SAY = '帰りのバス代が抜けていました。下の入力欄に、日付「2026-12-07」、交通手段「バス」、金額「230」、出発地「長町駅」、到着地「自宅」、領収書「なし」を入れましょう。'
            DEL = vis('td button:text-is("削除")', 0)
            BACK = btn_has('一覧に戻る')
        chapter(f'{course_id}-reedit-add', '承認者が明細を足す', ['再編集', '追加', '足す', '抜け', '承認者が直す'],
                seed=seed, prelude=TO_EDIT,
                pages=[dict(say=ADD_SAY, targets=ADD_FIELDS),
                       dict(say='「確定」を押しましょう。', targets=[click(vis('button:text-is("確定")'), label='確定', wait=1200)]),
                       dict(say='「✅ 保存して終了」を押しましょう。', targets=[click(btn_has('保存して終了'), label='保存して終了', wait=2500)])],
                done='明細を足して保存しました。確認の画面で承認します。')
        chapter(f'{course_id}-reedit-del', '承認者が明細を消す', ['再編集', '削除', '消す', '承認者が直す'],
                seed=seed, prelude=TO_EDIT,
                pages=[dict(say='明細の右の「' + ('✕' if kind == 'kobarai' else '削除') + '」を押しましょう。', note='確認が出たら「OK」を押します。',
                            targets=[click(DEL, label='削除', wait=1200)]),
                       dict(say='「✅ 保存して終了」を押しましょう。', targets=[click(btn_has('保存して終了'), label='保存して終了', wait=2500)])],
                done='明細を消して保存しました。')
        chapter(f'{course_id}-reedit-save', '直している途中で一時保存する', ['一時保存', '保存', '途中', 'あとで', '再編集'],
                seed=seed, prelude=TO_EDIT,
                pages=[dict(say='明細の「✏編集」を押しましょう。', targets=[click(vis('button:has-text("✏編集")', 0), label='✏編集', wait=1000)]),
                       dict(say=f'金額を「{AMT}」に直して、「✅ 上書き保存」を押しましょう。',
                            targets=[fill(vis('input[placeholder="¥"]', 0), AMT, label='金額'), click(vis('button:has-text("上書き保存")'), label='上書き保存', wait=1500)]),
                       dict(say='続きはあとでするので「💾 一時保存」を押しましょう。', targets=[click(btn_has('一時保存'), label='一時保存', wait=2000)])],
                done='直した内容を一時保存しました。')
        chapter(f'{course_id}-reedit-cancel', '直すのをやめる', ['キャンセル', 'やめる', '再編集', '直さない'],
                seed=seed, prelude=TO_EDIT,
                pages=[dict(say='明細の「✏編集」を押しましょう。', targets=[click(vis('button:has-text("✏編集")', 0), label='✏編集', wait=1000)]),
                       dict(say='直さないことにしました。明細の「キャンセル」を押しましょう。', targets=[click(vis('button:text-is("キャンセル")', 0), label='キャンセル', wait=800)]),
                       dict(say='再編集そのものをやめるときは、一番下の「キャンセル」を押します。押しましょう。',
                            note='キャンセルすると、開いたときの内容に戻ります。',
                            targets=[click(sel('button:text-is("キャンセル") >> nth=-1'), label='キャンセル', wait=2000)])],
                done='直さずに、確認の画面に戻りました。')
        chapter(f'{course_id}-reedit-back', '再編集の画面から戻る', ['戻る', '再編集', 'やめる'],
                seed=seed, prelude=TO_EDIT,
                pages=[dict(say='右上の「' + ('← 戻る' if kind == 'kobarai' else '← 一覧に戻る') + '」を押しましょう。', targets=[click(BACK, label='戻る', wait=2000)])],
                done='再編集の画面を閉じました。')
    if kind == 'commute':
        chapter(f'{course_id}-attendance', '申請者の勤怠情報を見る', ['勤怠', '勤怠情報', '出勤', '照らし合わせ', '確認'],
                seed=seed, prelude=TO_DETAIL,
                intro='通勤費は、出勤した日と合っているかを勤怠情報で確かめられます。',
                pages=[dict(say='右上の「📅 勤怠情報を表示」を押しましょう。', targets=[click(btn_has('勤怠情報を表示'), label='勤怠情報を表示', wait=1500)]),
                       dict(say='申請者の勤怠が出ました。見終わったら「📅 勤怠情報を閉じる」を押しましょう。',
                            targets=[click(btn_has('勤怠情報を閉じる'), label='勤怠情報を閉じる', wait=800)])],
                done='勤怠情報を閉じました。')
    return COURSE
