"""勤怠アプリ 客先承認者コース(メールアドレスでログイン)"""
from courses.kintai_lib import *
from courses.kintai_seed import seed_js  # noqa: F401

COURSE = dict(id='kintai_approver', app='勤怠', title='勤怠アプリ 客先承認者', site='site/kintai', port=8702, device='mobile',
              now='2026-12-10T09:00:00+09:00', chapters=[])
CH = COURSE['chapters']
MAIL = 'abc@de.co.jp'


def chapter(cid, title, keywords, pages, seed='apr', prelude=None, intro='', done=None):
    CH.append(dict(id=cid, title=title, keywords=keywords, seed=seed, prelude=prelude or [], pages=pages, intro=intro,
                   done=done or 'この章はクリアです。'))


chapter('k-apr-login', 'ログイン画面操作', ['ログイン', 'メールアドレス', 'パスワード', 'サインイン', '入れない'],
        intro='客先の承認者の方は、社員番号のかわりにメールアドレスでログインします。',
        pages=[dict(say=f'上の欄にメールアドレス「{MAIL}」、パスワードの欄に「pass0000」を入力して、「ログイン」を押しましょう。',
                    targets=[fill(LOGIN_ID, MAIL, label='メールアドレス'), fill(LOGIN_PW, 'pass0000', label='パスワード'),
                             click(LOGIN_BTN, label='ログイン', wait=1800)])],
        done='ログインできました。担当の社員の一覧(承認者モード)が表示されます。')

chapter('k-apr-remember', 'メールアドレスを記憶してログインする', ['記憶', 'ID', 'メールアドレス', '覚える', 'ログイン', '毎回'],
        pages=[dict(say='上の欄の右上にある「IDを記憶」にチェックを入れましょう。',
                    targets=[click(sel('label:has-text("IDを記憶") input'), label='IDを記憶', wait=300)]),
               dict(say=f'メールアドレス「{MAIL}」、パスワード「pass0000」を入力して、「ログイン」を押しましょう。',
                    targets=[fill(LOGIN_ID, MAIL, label='メールアドレス'), fill(LOGIN_PW, 'pass0000', label='パスワード'),
                             click(LOGIN_BTN, label='ログイン', wait=1800)])],
        done='ログインできました。次からはメールアドレスが入った状態でログイン画面が開きます。')

chapter('k-apr-forgot', 'パスワードを忘れたとき', ['パスワード', '忘れた', '再設定', 'リセット', 'ログインできない'],
        pages=[dict(say='ログイン画面の下にある「パスワードを忘れた場合」を押しましょう。',
                    targets=[click(btn_has('パスワードを忘れた場合'), label='パスワードを忘れた場合', wait=600)]),
               dict(say=f'メールアドレス「{MAIL}」を入力して、「リセット申請を送る」を押しましょう。',
                    targets=[fill(sel('input[placeholder="社員番号またはメールアドレス"]'), MAIL, label='メールアドレス'),
                             click(btn_has('リセット申請を送る'), label='リセット申請を送る', wait=1200)]),
               dict(say='メールに再設定用のリンクが送られました。「ログイン画面へ戻る」を押しましょう。',
                    note='「ログインへ戻る」(左上)を押すと、送らずにログイン画面に戻れます。',
                    targets=[click(btn_has('ログイン画面へ戻る'), label='ログイン画面へ戻る', wait=600)])],
        done='メールのリンクで新しいパスワードを決めたら、そのパスワードでログインします。')

TO_DASH = login(MAIL)
approver_chapters(chapter, 'k-apr', TO_DASH, 'apr')

chapter('k-apr-password', 'パスワードを変更する', ['パスワード', '変更', '鍵'],
        prelude=TO_DASH,
        pages=[dict(say='右上の鍵のボタンを押しましょう。', targets=[click(sel('header button:has(svg.lucide-key)'), label='鍵', wait=800)]),
               dict(say='新しいパスワード「hanako2026」を2回入力して、「変更を保存」を押しましょう。',
                    targets=[fill(sel('input[placeholder="新しいパスワード"]'), 'hanako2026', label='新しいパスワード'),
                             fill(sel('input[placeholder="確認用"]'), 'hanako2026', label='確認用'),
                             click(btn_has('変更を保存'), label='変更を保存', wait=1200)])],
        done='パスワードを変更できました。')

chapter('k-apr-logout', 'ログアウトする', ['ログアウト', '終了', 'サインアウト'],
        prelude=TO_DASH,
        pages=[dict(say='右上の扉のマークのボタンを押しましょう。',
                    targets=[click(sel('header button:has(svg.lucide-log-out)'), label='ログアウト', wait=1200)])],
        done='ログアウトしました。')
