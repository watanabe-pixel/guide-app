from courses.ringi_approver import build
from courses.ringi_seed import seed_js, U_NK  # noqa: F401
COURSE = build('ringi_ringi_approver', '経費アプリ 内勤 稟議承認者', U_NK, '0202', 'ringi', '稟議',
               '稟議の種別・件名・予算・内容を確かめます。')

from courses.ringi_lib import make_chapter, sel, btn_has, click
_ch = make_chapter(COURSE['chapters'])
_ch('ringi_ringi_approver-report', '報告を承認する', ['報告', '報告書', '報告承認', '実績', '承認'],
    seed='st_rep_ringi', now='2026-12-21T09:00:00+09:00',
    prelude=[click(sel('button:has-text("承認") >> nth=0'), wait=800), click(btn_has('承認待ち一覧'), wait=1500)],
    intro='承認した稟議の報告(実際にかかった金額)が出されると、「報告承認待ち」で一覧に出ます。',
    pages=[dict(say='「報告承認待ち」の稟議の右の「確認」を押しましょう。', targets=[click(sel('tr:has-text("報告承認待ち") button:has-text("確認")'), label='確認', wait=2500)]),
           dict(say='報告の内容(交通費・宿泊費・合計)を確かめて、下の「承認する」を押しましょう。',
                targets=[click(sel('button:has-text("承認する")'), label='承認する', wait=4000)])],
    done='報告を承認しました。この稟議は完了です。')

# ---- ここから: ボタン・チェックを全部練習するための章(稟議承認者だけのもの) ----
from courses.ringi_lib import fill, vis  # noqa: E402
_TO_LIST = [click(sel('button:has-text("承認") >> nth=0'), wait=800), click(btn_has('承認待ち一覧'), wait=1500)]
_TO_DETAIL = _TO_LIST + [click(sel('tr:has-text("承認待ち") button:has-text("確認")'), wait=2500)]
_REEDIT = btn_has('承認者として内容を再編集する')

_ch('ringi_ringi_approver-reedit', '承認者が稟議の内容を直す', ['再編集', '修正', '直す', '承認者が直す', '予算'],
    seed='apv_ringi', prelude=_TO_DETAIL,
    intro='少しの間違いなら、差戻さずに承認者が直せます。件名は承認者は変えられません。',
    pages=[dict(say='「✏️ 承認者として内容を再編集する」を押しましょう。', note='確認が出たら「OK」を押します。',
                targets=[click(_REEDIT, label='再編集', wait=2000)]),
           dict(say='下に「稟議内容の再編集」が出ました。想定予算額を「40000」に直しましょう。',
                targets=[fill(vis('input[placeholder="¥ 0"]', 0), '40000', label='想定予算額')]),
           dict(say='一番下の「再申請する」を押して、直した内容を保存しましょう。', note='確認が出たら「OK」を押します。',
                targets=[click(vis('button:has-text("再申請する")'), label='再申請する', wait=4000)])],
    done='直した内容で保存しました。')

_ch('ringi_ringi_approver-reedit-cancel', '稟議の再編集をやめる', ['キャンセル', 'やめる', '再編集', '直さない'],
    seed='apv_ringi', prelude=_TO_DETAIL + [click(_REEDIT, wait=2000)],
    pages=[dict(say='直さないときは、再編集の一番下の「キャンセル」を押します。押しましょう。',
                targets=[click(sel('button:text-is("キャンセル") >> nth=-1'), label='キャンセル', wait=2000)])],
    done='再編集をやめました。')

_ch('ringi_ringi_approver-report-reject', '報告を差戻しする', ['報告', '報告書', '差戻し', '差し戻し', '報告差戻し', '修正依頼'],
    seed='st_rep_ringi', now='2026-12-21T09:00:00+09:00', prelude=_TO_LIST,
    intro='報告の内容(実際の金額や領収書)に直してほしいところがあるときは、報告を差戻しします。',
    pages=[dict(say='「報告承認待ち」の稟議の右の「確認」を押しましょう。', targets=[click(sel('tr:has-text("報告承認待ち") button:has-text("確認")'), label='確認', wait=2500)]),
           dict(say='コメント欄に「宿泊費の領収書を付けてください」と入力しましょう。',
                targets=[fill(vis('textarea', 0), '宿泊費の領収書を付けてください', label='コメント')]),
           dict(say='「差戻し」を押しましょう。', note='差戻しのときはコメントが必須です。',
                targets=[click(sel('button:has-text("差戻し") >> nth=0'), label='差戻し', wait=3500)])],
    done='報告を差戻しました。申請者が報告を直して、もう一度出します。')
