"""勤怠アプリ 社員コース(外勤社員・有給確認あり)"""
from courses.kintai_lib import *
from courses.kintai_seed import seed_js  # noqa: F401

COURSE = dict(id='kintai_employee', app='勤怠', title='勤怠アプリ 社員', site='site/kintai', port=8701, device='mobile',
              now='2026-12-10T09:00:00+09:00', chapters=[])
CH = COURSE['chapters']


def chapter(cid, title, keywords, pages, seed='emp', prelude=None, intro='', done=None):
    CH.append(dict(id=cid, title=title, keywords=keywords, seed=seed, prelude=prelude or [], pages=pages, intro=intro,
                   done=done or 'この章はクリアです。'))


def employee_chapters(chapter, P, no, sp):
    """社員の入力まわりの章(社員コースと社員兼承認者コースで共通)。P=章IDの頭 / no=社員番号 / sp=シードの頭"""
    chapter(P + '01', 'ログイン画面操作', ['ログイン', 'サインイン', '社員番号', 'パスワード', 'ID', '入れない'],
            intro='勤怠アプリを開くと、最初にログイン画面が表示されます。',
            pages=[dict(say='社員番号の欄に「' + no + '」、パスワードの欄に「pass0000」を入力して、「ログイン」ボタンを押してみましょう。',
                        targets=[fill(LOGIN_ID, no, label='社員番号'), fill(LOGIN_PW, 'pass0000', label='パスワード'),
                                 click(LOGIN_BTN, label='ログイン', wait=1500)])],
            done='ログインできました。統合業務ポータルが表示されます。')

    chapter(P + '02', '初回ログインとパスワード変更', ['初回', '初めて', 'パスワード変更', '初期パスワード', 'pass0000', 'ログイン'],
            seed=sp + '_first',
            intro='初めてログインしたとき(初期パスワードのとき)は、パスワードの変更画面が出ます。',
            pages=[dict(say='社員番号「' + no + '」と、会社から伝えられた初期パスワード「pass0000」でログインしましょう。',
                        targets=[fill(LOGIN_ID, no, label='社員番号'), fill(LOGIN_PW, 'pass0000', label='パスワード'),
                                 click(LOGIN_BTN, label='ログイン', wait=1500)]),
                   dict(say='パスワードの変更画面が出ました。新しいパスワード「sendai2026」を2回入力して、「パスワードを変更して続ける」を押しましょう。',
                        targets=[fill(sel('input[placeholder="新しいパスワード"]'), 'sendai2026', label='新しいパスワード'),
                                 fill(sel('input[placeholder="確認用"]'), 'sendai2026', label='確認用'),
                                 click(btn_has('パスワードを変更して続ける'), label='変更', wait=1200)])],
            done='パスワードを変更できました。次からは新しいパスワードでログインします。')

    chapter(P + '03', 'ポータルから勤怠入力へ', ['ポータル', '勤怠管理', 'モード', '勤怠入力', 'メニュー', 'トップ'],
            prelude=login(no),
            pages=[dict(say='統合業務ポータルです。勤怠を入力するので「勤怠管理」を押しましょう。',
                        targets=[click(btn_has('勤怠管理'), label='勤怠管理', wait=1500)]),
                   dict(say='モードを選ぶ画面です。自分の勤怠を入力するので「勤怠入力」を押しましょう。',
                        targets=[click(btn_has('勤怠入力'), label='勤怠入力', wait=1500)])],
            done='今月の勤怠一覧(カレンダー)が表示されました。')

    chapter(P + '04', '勤怠を入力して申請する', ['勤怠入力', '申請', '出勤', '退勤', '始業', '終業', '打刻', '日々'],
            prelude=to_list(no),
            pages=[dict(say='今日(10日)の勤怠を入力します。一覧の「10 木」の行を押しましょう。',
                        targets=[click(day_row(10), label='10日', wait=1200)]),
                   dict(say='始業に「08:00」、終業に「17:00」を入力して、「申請」ボタンを押しましょう。休憩は最初から1時間(01:00)が入っています。',
                        targets=[fill(START, '08:00', label='始業'), fill(END, '17:00', label='終業'),
                                 click(SUBMIT, label='申請', wait=1800)])],
            done='申請できました。10日の行に「申」(申請中)のマークが付きます。担当の承認者が承認すると「承」になります。')

    chapter(P + '05', '前回の時間をコピーして申請する', ['コピー', '前回', '同じ時間', '時間', '申請'],
            prelude=to_list(no),
            pages=[dict(say='10日の行を押しましょう。', targets=[click(day_row(10), label='10日', wait=1200)]),
                   dict(say='前の日と同じ時間で働いた日は「前回の時間をコピー」を押すと、始業・終業・休憩がまとめて入ります。押してみましょう。',
                        targets=[click(btn_has('前回の時間をコピー'), label='前回の時間をコピー', wait=500)]),
                   dict(say='時間が入りました。内容を確かめて「申請」を押しましょう。',
                        targets=[click(SUBMIT, label='申請', wait=1800)])],
            done='コピーした時間で申請できました。')

    chapter(P + '06', '一時保存して、あとから申請する', ['保存', '一時保存', '下書き', '保', 'あとで', '申請'],
            prelude=to_list(no),
            pages=[dict(say='10日の行を押しましょう。', targets=[click(day_row(10), label='10日', wait=1200)]),
                   dict(say='まだ申請しないで、入力だけ残しておくこともできます。始業「08:00」、終業「18:00」を入力して「保存」を押しましょう。',
                        targets=[fill(START, '08:00', label='始業'), fill(END, '18:00', label='終業'),
                                 click(SAVE, label='保存', wait=1800)]),
                   dict(say='10日の行に「保」(保存のみ・未申請)のマークが付きました。上の「今月の未対応」にも「未申請 1日」と出ます。もう一度10日の行を押しましょう。',
                        targets=[click(day_row(10), label='10日', wait=1200)]),
                   dict(say='保存した内容が入っています。このまま「申請」を押しましょう。',
                        targets=[click(SUBMIT, label='申請', wait=1800)])],
            done='保存しておいた勤怠を申請できました。「保」のままだと承認者には届かないので、忘れずに申請しましょう。')

    chapter(P + '07', '有給休暇(1日)を申請する', ['有給', '有休', '年休', '休暇', '1日', '休み', '有給申請'],
            prelude=to_list(no),
            pages=[dict(say='11日(金)に有給休暇を取ります。11日の行を押しましょう。', targets=[click(day_row(11), label='11日', wait=1200)]),
                   dict(say='「ステータス・申請区分」で「有給(1日)」を選びましょう。',
                        targets=[select(STATUS, '有給(1日)', label='申請区分')]),
                   dict(say='有給(1日)のときは勤務時間の入力はいりません(時間の欄は入力できなくなります)。「申請」を押しましょう。',
                        targets=[click(SUBMIT, label='申請', wait=1800)])],
            done='有給休暇を申請できました。残りの日数は「有給確認」で見られます。')

    chapter(P + '08', '有給休暇(半日)を申請する', ['有給', '有休', '半日', '半休', '午前', '午後', '休暇'],
            prelude=to_list(no),
            pages=[dict(say='11日の行を押しましょう。', targets=[click(day_row(11), label='11日', wait=1200)]),
                   dict(say='申請区分で「有給(半日)」を選びましょう。', targets=[select(STATUS, '有給(半日)', label='申請区分')]),
                   dict(say='半日は働いた時間を入れます。始業「08:00」、終業「13:00」(休憩1時間で4時間)を入力して、「申請」を押しましょう。',
                        note='有給(半日)は4時間を超えて働けません。超えるときは備考に残りの時間を書いて、担当営業に連絡します。',
                        targets=[fill(START, '08:00', label='始業'), fill(END, '13:00', label='終業'),
                                 click(SUBMIT, label='申請', wait=1800)])],
            done='有給(半日)を申請できました。')

    chapter(P + '09', '遅刻・早退を申請する', ['遅刻', '早退', '遅れ', '途中で帰る'],
            prelude=to_list(no),
            pages=[dict(say='10日の行を押しましょう。', targets=[click(day_row(10), label='10日', wait=1200)]),
                   dict(say='申請区分で「遅刻・早退」を選びましょう。', targets=[select(STATUS, '遅刻・早退', label='申請区分')]),
                   dict(say='実際に働いた時間を入れます。始業「10:00」、終業「17:00」、備考に「通院のため」と入力して、「申請」を押しましょう。',
                        targets=[fill(START, '10:00', label='始業'), fill(END, '17:00', label='終業'),
                                 fill(NOTE, '通院のため', label='備考'), click(SUBMIT, label='申請', wait=1800)])],
            done='遅刻・早退を申請できました。')

    chapter(P + '10', '欠勤を申請する', ['欠勤', '休み', '病欠', '体調不良'],
            prelude=to_list(no),
            pages=[dict(say='10日の行を押しましょう。', targets=[click(day_row(10), label='10日', wait=1200)]),
                   dict(say='申請区分で「欠勤」を選びましょう。', targets=[select(STATUS, '欠勤', label='申請区分')]),
                   dict(say='欠勤のときは勤務時間の入力はいりません。「申請」を押しましょう。', targets=[click(SUBMIT, label='申請', wait=1800)])],
            done='欠勤を申請できました。')

    chapter(P + '11', '特別休暇(特休)を申請する', ['特別', '特休', '慶弔', '忌引', '休暇', '特別休暇'],
            prelude=to_list(no),
            pages=[dict(say='11日の行を押しましょう。', targets=[click(day_row(11), label='11日', wait=1200)]),
                   dict(say='申請区分で「特別(1日)」を選びましょう。', targets=[select(STATUS, '特別(1日)', label='申請区分')]),
                   dict(say='特休は理由の備考が必須です。備考に「親族の葬儀のため」と入力して、「申請」を押しましょう。',
                        targets=[fill(NOTE, '親族の葬儀のため', label='備考'), click(SUBMIT, label='申請', wait=1800)])],
            done='特別休暇を申請できました。')

    chapter(P + '12', '振替を申請する(この日は休み)', ['振替', '振休', '振り替え', '休日出勤', '代休', '休み'],
            prelude=to_list(no),
            intro='振替は「休む日」と「代わりに出勤する日」の2日をセットで申請します。この章は「休む日」から入力する方法です。',
            pages=[dict(say='11日(金)を休んで、12日(土)に出勤します。11日の行を押しましょう。', targets=[click(day_row(11), label='11日', wait=1200)]),
                   dict(say='申請区分で「振替」を選びましょう。', targets=[select(STATUS, '振替', label='申請区分', wait=800)]),
                   dict(say='11日はどちらかを聞かれます。11日は休むので「① この日は休み」を押しましょう。',
                        targets=[click(btn_has('この日は休み'), label='① この日は休み', wait=800)]),
                   dict(say='振替先日付(代わりに出勤する日)に「2026-12-12」を入力して、「申請」を押しましょう。',
                        targets=[fill(TRANSFER_DATE, '2026-12-12', label='振替先日付'), click(SUBMIT, label='申請', wait=2500)]),
                   dict(say='自動で12日(出勤する日)の画面に移りました。時間が決まっていれば入力して申請します。始業「08:00」、終業「17:00」を入れて「申請」を押しましょう。',
                        note='まだ時間が決まっていないときは「保存」だけ押して、決まったら入力して「申請」します。',
                        targets=[fill(START, '08:00', label='始業'), fill(END, '17:00', label='終業'), click(SUBMIT, label='申請', wait=1800)])],
            done='振替を申請できました。11日は振替の休日、12日はその振替日になります。')

    chapter(P + '13', '振替を申請する(この日は出勤)', ['振替', '振休', '振り替え', '休日出勤', '代休', '出勤'],
            prelude=to_list(no),
            intro='休日に出勤した日から入力する方法です。',
            pages=[dict(say='12日(土)に出勤して、14日(月)に休みます。12日の行を押しましょう。', targets=[click(day_row(12), label='12日', wait=1200)]),
                   dict(say='申請区分で「振替」を選びましょう。', targets=[select(STATUS, '振替', label='申請区分', wait=800)]),
                   dict(say='12日は出勤したので「② この日は出勤」を押しましょう。', targets=[click(btn_has('この日は出勤'), label='② この日は出勤', wait=800)]),
                   dict(say='12日に働いた時間を入れます。始業「08:00」、終業「17:00」を入力しましょう。',
                        targets=[fill(START, '08:00', label='始業'), fill(END, '17:00', label='終業')]),
                   dict(say='振替先日付(代わりに休む日)に「2026-12-14」を入力して、「申請」を押しましょう。',
                        targets=[fill(TRANSFER_DATE, '2026-12-14', label='振替先日付'), click(SUBMIT, label='申請', wait=2500)])],
            done='振替を申請できました。12日が出勤、14日が振替の休日として登録されます。')

    chapter(P + '14', '派遣先指示の休日を申請する', ['派遣先指示', '現場都合', '中止', '休工', '雨天', '休日'],
            prelude=to_list(no),
            pages=[dict(say='11日の行を押しましょう。', targets=[click(day_row(11), label='11日', wait=1200)]),
                   dict(say='現場の都合で休みになった日は、申請区分で「派遣先指示休日」を選びます。選びましょう。',
                        targets=[select(STATUS, '派遣先指示休日', label='申請区分')]),
                   dict(say='理由の備考が必須です。備考に「現場の作業中止のため」と入力して、「申請」を押しましょう。',
                        note='派遣先指示のときは、担当営業へも必ず連絡してください。',
                        targets=[fill(NOTE, '現場の作業中止のため', label='備考'), click(SUBMIT, label='申請', wait=1800)])],
            done='派遣先指示休日を申請できました。')

    chapter(P + '15', '否認された勤怠を直して申請し直す', ['否認', '差戻し', '差し戻し', '却下', '再申請', '修正', '否'],
            seed=sp + '_reject', prelude=to_list(no),
            pages=[dict(say='「今月の未対応」に「差戻し 1日」と出ています。押すと否認された日が開きます。押しましょう。',
                        targets=[click(btn_has('差戻し'), label='差戻し', wait=1200)]),
                   dict(say='9日が否認されました。終業を「17:00」に直して、「申請」を押しましょう。',
                        targets=[fill(END, '17:00', label='終業'), click(SUBMIT, label='申請', wait=1800)])],
            done='直した内容で申請し直せました。')

    chapter(P + '16', '申請を取り消す(リセット)', ['取消', '取り消し', 'キャンセル', 'リセット', '間違えた', '削除', '申請中'],
            seed=sp + '_pending', prelude=to_list(no),
            pages=[dict(say='10日は申請中(承認待ち)です。申請中の日は直せないので、取り消して入力し直します。10日の行を押しましょう。',
                        targets=[click(day_row(10), label='10日', wait=1200)]),
                   dict(say='「リセット」を押しましょう。', targets=[click(RESET, label='リセット', wait=1500)])],
            done='10日の申請を取り消しました。入力し直して、もう一度申請できます。')

    chapter(P + '17', '前の月の勤怠を見る', ['先月', '前月', '月の切り替え', '過去', '履歴', '翌月'],
            prelude=to_list(no),
            pages=[dict(say='一覧の上の「◀」を押すと前の月に、「▶」を押すと次の月に切り替わります。「◀」を押しましょう。',
                        targets=[click(MONTH_PREV, label='前の月', wait=1200)])],
            done='11月の勤怠が表示されました。')

    chapter(P + '18', '有給の残り日数を確認する', ['有給', '有休', '残日数', '残り', '有給確認', '年5日', '付与'],
            prelude=login(no) + [click(btn_has('勤怠管理'), wait=1500)],
            pages=[dict(say='モードを選ぶ画面で「有給確認」を押しましょう。', targets=[click(btn_has('有給確認'), label='有給確認', wait=2000)])],
            done='有給の残り日数、年5日の取得状況、次回の付与日を確認できます。')

    chapter(P + '19', '2か月先までの有給予定を記入する', ['有給予定', '有給', '予定', '2か月', '先の予定'],
            prelude=to_list(no),
            intro='有給休暇を取る予定が決まっていたら、2か月先まで前もって記入しておきます。',
            pages=[dict(say='一覧の上にある緑のボタン「2か月先までの有給予定記入」を押しましょう。',
                        targets=[click(btn_has('2か月先までの有給予定記入'), label='有給予定記入', wait=1500)]),
                   dict(say='「有給予定を登録する」を押しましょう。', targets=[click(btn_has('有給予定を登録する'), label='有給予定を登録する', wait=600)]),
                   dict(say='2027年1月8日(金)に1日休む予定を入れます。「有給取得開始日」を押しましょう。',
                        targets=[click(btn_has('有給取得開始日'), label='有給取得開始日', wait=600)]),
                   dict(say='カレンダーが出ました。2027年1月の「8」を押しましょう。', targets=[click(cal_day('2027年1月', 8), label='1月8日', wait=600)]),
                   dict(say='続けて終了日を選びます。1日だけなので、もう一度「8」を押しましょう。', targets=[click(cal_day('2027年1月', 8), label='1月8日', wait=600)]),
                   dict(say='開始日と終了日が1月8日になりました。「1日」が選ばれていることを確かめて、「登録する」を押しましょう。',
                        targets=[click(btn('登録する'), label='登録する', wait=1500)])],
            done='有給予定を登録できました。勤怠一覧の1月8日に「有給使用予定日」と出ます。')

    chapter(P + '20', 'パスワードを変更する', ['パスワード', '変更', '鍵', 'パスワード変更'],
            prelude=to_list(no),
            pages=[dict(say='右上の鍵のボタンを押しましょう。', targets=[click(sel('header button:has(svg.lucide-key)'), label='鍵', wait=800)]),
                   dict(say='新しいパスワード「sendai2027」を2回入力して、「変更を保存」を押しましょう。',
                        targets=[fill(sel('input[placeholder="新しいパスワード"]'), 'sendai2027', label='新しいパスワード'),
                                 fill(sel('input[placeholder="確認用"]'), 'sendai2027', label='確認用'),
                                 click(btn_has('変更を保存'), label='変更を保存', wait=1200)])],
            done='パスワードを変更できました。')

    chapter(P + '21', 'ログアウトする', ['ログアウト', '終了', '閉じる', 'サインアウト'],
            prelude=to_list(no),
            pages=[dict(say='右上の「ログアウト」のボタン(扉のマーク)を押しましょう。',
                        targets=[click(sel('header button:has(svg.lucide-log-out)'), label='ログアウト', wait=1200)])],
            done='ログアウトしました。ログイン画面に戻ります。')


    # ---- ここから: ボタン・チェックを全部練習するための章 ----
    chapter(P + '22', 'IDを記憶してログインする', ['ID', '記憶', '社員番号', '覚える', '保存', 'ログイン', '毎回'],
            intro='「IDを記憶」にチェックを入れてログインすると、次から社員番号が最初から入った状態になります。',
            pages=[dict(say='社員番号の欄の右上にある「IDを記憶」にチェックを入れましょう。',
                        targets=[click(sel('label:has-text("IDを記憶") input'), label='IDを記憶', wait=300)]),
                   dict(say='社員番号「' + no + '」、パスワード「pass0000」を入力して、「ログイン」を押しましょう。',
                        targets=[fill(LOGIN_ID, no, label='社員番号'), fill(LOGIN_PW, 'pass0000', label='パスワード'),
                                 click(LOGIN_BTN, label='ログイン', wait=1500)])],
            done='ログインできました。次からは社員番号が入った状態でログイン画面が開きます。')

    chapter(P + '23', 'パスワードを忘れたとき', ['パスワード', '忘れた', 'わからない', '再設定', 'リセット', 'ログインできない'],
            pages=[dict(say='ログイン画面の下にある「パスワードを忘れた場合」を押しましょう。',
                        targets=[click(btn_has('パスワードを忘れた場合'), label='パスワードを忘れた場合', wait=600)]),
                   dict(say='自分の社員番号「' + no + '」を入力して、「リセット申請を送る」を押しましょう。',
                        targets=[fill(sel('input[placeholder="社員番号またはメールアドレス"]'), no, label='ID'),
                                 click(btn_has('リセット申請を送る'), label='リセット申請を送る', wait=1200)]),
                   dict(say='登録されているメールアドレスに、再設定用のリンクが送られました。「ログイン画面へ戻る」を押しましょう。',
                        note='メールのリンクを開いて、新しいパスワードを決めます。メールが届かないときは担当営業に連絡してください。',
                        targets=[click(btn_has('ログイン画面へ戻る'), label='ログイン画面へ戻る', wait=600)])],
            done='ログイン画面に戻りました。メールのリンクで新しいパスワードを決めたら、そのパスワードでログインします。')

    chapter(P + '24', 'パスワードの再設定をやめて戻る', ['パスワード', '再設定', '戻る', 'やめる', 'ログインへ戻る'],
            pages=[dict(say='「パスワードを忘れた場合」を押しましょう。',
                        targets=[click(btn_has('パスワードを忘れた場合'), label='パスワードを忘れた場合', wait=600)]),
                   dict(say='やっぱりパスワードを思い出したときは、左上の「ログインへ戻る」を押します。押しましょう。',
                        targets=[click(btn_has('ログインへ戻る'), label='ログインへ戻る', wait=600)])],
            done='ログイン画面に戻りました。')

    chapter(P + '25', '休憩の区分を選んで申請する(夜勤)', ['休憩', '区分', '深夜休憩', '夜勤', '深夜', '法定深夜休憩', '休憩区分'],
            prelude=to_list(no),
            intro='休憩の区分は「通常休憩」「深夜休憩」「法定深夜休憩」から選びます。',
            pages=[dict(say='10日の行を押しましょう。', targets=[click(day_row(10), label='10日', wait=1200)]),
                   dict(say='夜勤の日です。始業「20:00」、終業「05:00」を入力しましょう。',
                        targets=[fill(START, '20:00', label='始業'), fill(END, '05:00', label='終業')]),
                   dict(say='休憩の区分を「深夜休憩」に変えて、「申請」を押しましょう。',
                        targets=[select(BREAK_TYPE, '深夜休憩', label='休憩の区分'), click(SUBMIT, label='申請', wait=1800)])],
            done='休憩の区分を変えて申請できました。')

    chapter(P + '26', '休憩を追加する', ['休憩', '追加', '休憩を追加', '2回', '深夜休憩', '夜勤', '休憩区分'],
            prelude=to_list(no),
            intro='区分の違う休憩を取った日は、休憩を追加して2つ(3つ)に分けて入力します。',
            pages=[dict(say='10日の行を押しましょう。', targets=[click(day_row(10), label='10日', wait=1200)]),
                   dict(say='始業「17:00」、終業「06:00」を入力しましょう。',
                        targets=[fill(START, '17:00', label='始業'), fill(END, '06:00', label='終業')]),
                   dict(say='夕方に1時間の通常休憩、夜中に1時間の深夜休憩を取りました。休憩の下の「＋ 休憩を追加」を押しましょう。',
                        targets=[click(btn_has('休憩を追加'), label='＋ 休憩を追加', wait=500)]),
                   dict(say='2つ目の休憩の欄が出ました。時間に「01:00」を入力して、区分で「深夜休憩」を選びましょう。',
                        targets=[fill(EXTRA1_TIME, '01:00', label='2つ目の休憩の時間'), select(EXTRA1_TYPE, '深夜休憩', label='2つ目の休憩の区分')]),
                   dict(say='「申請」を押しましょう。', targets=[click(SUBMIT, label='申請', wait=1800)])],
            done='休憩を2つに分けて申請できました。')

    chapter(P + '27', '追加した休憩を消す', ['休憩', '削除', '消す', '✕', '間違えた', '追加'],
            prelude=to_list(no),
            pages=[dict(say='10日の行を押しましょう。', targets=[click(day_row(10), label='10日', wait=1200)]),
                   dict(say='「＋ 休憩を追加」を押しましょう。', targets=[click(btn_has('休憩を追加'), label='＋ 休憩を追加', wait=500)]),
                   dict(say='追加した休憩がいらなかったときは、右の「✕」を押すと消えます。押しましょう。',
                        targets=[click(sel('button[title="この追加休憩を削除"]'), label='✕', wait=500)])],
            done='追加した休憩の欄が消えました。')

    chapter(P + '28', '特殊法定外休日判定にチェックを付ける', ['特殊法定外', '休日判定', '〇', 'チェック', '休日', '法定外'],
            prelude=to_list(no),
            intro='特殊法定外休日にあたる日は、勤怠の画面のチェックを入れて申請します。対象かどうか分からないときは担当営業に確認してください。',
            pages=[dict(say='13日の行を押しましょう。', targets=[click(day_row(13), label='13日', wait=1200)]),
                   dict(say='始業「08:00」、終業「17:00」を入力しましょう。',
                        targets=[fill(START, '08:00', label='始業'), fill(END, '17:00', label='終業')]),
                   dict(say='「特殊法定外休日判定 (〇)」にチェックを入れて、「申請」を押しましょう。',
                        targets=[click(SPECIAL, label='特殊法定外休日判定', wait=300), click(SUBMIT, label='申請', wait=1800)])],
            done='特殊法定外休日として申請できました。')

    chapter(P + '29', '入力をやめて一覧に戻る', ['戻る', '一覧', 'やめる', 'カレンダー', '閉じる'],
            prelude=to_list(no),
            pages=[dict(say='10日の行を押しましょう。', targets=[click(day_row(10), label='10日', wait=1200)]),
                   dict(say='入力しないで一覧に戻るときは、左上の「戻る」を押します。押しましょう。',
                        targets=[click(sel('button:has-text("戻る")'), label='戻る', wait=1000)])],
            done='勤怠の一覧に戻りました。保存も申請もしていないので、10日は空のままです。')

    chapter(P + '30', '振替をやめる(キャンセル)', ['振替', 'キャンセル', 'やめる', '間違えた', '振り替え'],
            prelude=to_list(no),
            pages=[dict(say='11日の行を押しましょう。', targets=[click(day_row(11), label='11日', wait=1200)]),
                   dict(say='申請区分で「振替」を選びましょう。', targets=[select(STATUS, '振替', label='申請区分', wait=800)]),
                   dict(say='間違えて振替を選んだときは「キャンセル」を押します。押しましょう。',
                        targets=[click(btn('キャンセル'), label='キャンセル', wait=600)])],
            done='振替をやめました。申請区分は空に戻ります。')

    TO_PLAN = to_list(no) + [click(btn_has('2か月先までの有給予定記入'), wait=1500)]
    chapter(P + '31', '有給予定を半日で登録する', ['有給予定', '半日', '半休', '有給', '予定'],
            prelude=TO_PLAN,
            pages=[dict(say='「有給予定を登録する」を押しましょう。', targets=[click(btn_has('有給予定を登録する'), label='有給予定を登録する', wait=600)]),
                   dict(say='「有給取得開始日」を押しましょう。', targets=[click(btn_has('有給取得開始日'), label='有給取得開始日', wait=600)]),
                   dict(say='2027年1月の「8」を押しましょう。', targets=[click(cal_day('2027年1月', 8), label='1月8日', wait=600)]),
                   dict(say='終了日も同じ「8」を押しましょう。', targets=[click(cal_day('2027年1月', 8), label='1月8日', wait=600)]),
                   dict(say='半日だけ休むので「半日」を押して、「登録する」を押しましょう。',
                        note='半日は、開始日と終了日が同じ日のときだけ選べます。',
                        targets=[click(btn('半日'), label='半日', wait=300), click(btn('登録する'), label='登録する', wait=1500)])],
            done='半日の有給予定を登録できました。')

    chapter(P + '32', '有給予定を何日か続けて登録する', ['有給予定', '連休', '複数日', '何日', '終了日', '有給', '予定'],
            prelude=TO_PLAN,
            pages=[dict(say='「有給予定を登録する」を押しましょう。', targets=[click(btn_has('有給予定を登録する'), label='有給予定を登録する', wait=600)]),
                   dict(say='1月6日(水)から8日(金)まで休む予定を入れます。「有給取得開始日」を押しましょう。',
                        targets=[click(btn_has('有給取得開始日'), label='有給取得開始日', wait=600)]),
                   dict(say='2027年1月の「6」を押しましょう。', targets=[click(cal_day('2027年1月', 6), label='1月6日', wait=600)]),
                   dict(say='続けて終了日を選びます。「8」を押しましょう。', targets=[click(cal_day('2027年1月', 8), label='1月8日', wait=600)]),
                   dict(say='1月6日〜1月8日になりました。「登録する」を押しましょう。', targets=[click(btn('登録する'), label='登録する', wait=1500)])],
            done='3日分の有給予定を登録できました。期間の中の土日祝は登録されません。')

    chapter(P + '33', '有給予定の登録をやめる', ['有給予定', 'やめる', 'キャンセル', '有給', '予定'],
            prelude=TO_PLAN,
            pages=[dict(say='「有給予定を登録する」を押しましょう。', targets=[click(btn_has('有給予定を登録する'), label='有給予定を登録する', wait=600)]),
                   dict(say='登録しないときは「やめる」を押します。押しましょう。', targets=[click(btn('やめる'), label='やめる', wait=500)])],
            done='入力欄が閉じました。何も登録されていません。')

    chapter(P + '34', '有給予定を取り消す', ['有給予定', '取消', '取り消し', '削除', 'キャンセル', '有給', '予定'],
            seed=sp + '_plan', prelude=TO_PLAN,
            pages=[dict(say='「登録した有給予定」に1月8日の予定があります。休まないことになったので、右の「取消」を押しましょう。',
                        note='確認の画面が出たら「OK」を押します。',
                        targets=[click(btn('取消'), label='取消', wait=1200)]),
                   dict(say='予定を取り消しました。左上の「戻る」を押して、勤怠の一覧に戻りましょう。',
                        targets=[click(sel('header button:has-text("戻る")'), label='戻る', wait=1200)])],
            done='勤怠の一覧に戻りました。1月8日の「有給使用予定日」は消えています。')

    chapter(P + '35', '有給確認の画面から戻る', ['有給確認', '戻る', 'モード', '有給'],
            prelude=login(no) + [click(btn_has('勤怠管理'), wait=1500), click(btn_has('有給確認'), wait=2000)],
            pages=[dict(say='有給を確認したら、左上の「戻る」を押します。押しましょう。',
                        targets=[click(sel('header button:has-text("戻る")'), label='戻る', wait=1200)])],
            done='モードを選ぶ画面に戻りました。')

    chapter(P + '36', '勤怠の一覧からモード選択に戻る', ['戻る', 'モード', 'モード選択', '一覧', '切り替え'],
            prelude=to_list(no),
            pages=[dict(say='一覧の左上の「＜」を押すと、モードを選ぶ画面に戻ります。押しましょう。',
                        targets=[click(sel('header button:has(svg.lucide-chevron-left)'), label='＜', wait=1200)])],
            done='モードを選ぶ画面に戻りました。')

    chapter(P + '37', '勤怠の一覧からポータルに戻る', ['ポータル', '戻る', '業務ポータル', 'トップ', '経費'],
            prelude=to_list(no),
            pages=[dict(say='経費の入力など、ほかの仕事をするときはポータルに戻ります。右上の「🏢 ポータル」を押しましょう。',
                        targets=[click(btn_has('ポータル'), label='🏢 ポータル', wait=1500)])],
            done='統合業務ポータルに戻りました。')

    chapter(P + '38', 'モード選択からポータルに戻る', ['ポータル', '戻る', '業務ポータル', 'モード'],
            prelude=login(no) + [click(btn_has('勤怠管理'), wait=1500)],
            pages=[dict(say='モードを選ぶ画面の下にある「🏢 業務ポータルへ戻る」を押しましょう。',
                        targets=[click(btn_has('業務ポータルへ戻る'), label='業務ポータルへ戻る', wait=1500)])],
            done='統合業務ポータルに戻りました。')

    chapter(P + '39', 'ポータルからログアウトする', ['ログアウト', 'ポータル', '終了', 'サインアウト'],
            prelude=login(no),
            pages=[dict(say='統合業務ポータルの一番下にある「🚪 ログアウト」を押しましょう。',
                        targets=[click(btn_has('ログアウト'), label='ログアウト', wait=1200)])],
            done='ログアウトしました。')


employee_chapters(chapter, 'k-emp-', '0001', 'emp')
