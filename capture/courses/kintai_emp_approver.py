"""勤怠アプリ 社員兼承認者コース(モード選択から: 勤怠入力 / 有給確認 / 承認作業)"""
from courses.kintai_lib import *
from courses.kintai_seed import seed_js  # noqa: F401
from courses.kintai_employee import employee_chapters

COURSE = dict(id='kintai_emp_approver', app='勤怠', title='勤怠アプリ 社員兼承認者', site='site/kintai', port=8703, device='mobile',
              now='2026-12-10T09:00:00+09:00', chapters=[])
CH = COURSE['chapters']
NO = '0005'


def chapter(cid, title, keywords, pages, seed='ea', prelude=None, intro='', done=None):
    CH.append(dict(id=cid, title=title, keywords=keywords, seed=seed, prelude=prelude or [], pages=pages, intro=intro,
                   done=done or 'この章はクリアです。'))


TO_MODE = login(NO) + [click(btn_has('勤怠管理'), wait=1500)]
TO_DASH = TO_MODE + [click(btn_has('承認作業'), wait=1500)]

chapter('k-ea-mode', 'モードを選ぶ', ['モード', 'モード選択', '勤怠入力', '有給確認', '承認作業', 'ポータル', 'ログイン'],
        prelude=login(NO),
        intro='社員兼承認者は、自分の勤怠の入力と、担当の社員の承認の両方を行います。',
        pages=[dict(say='統合業務ポータルで「勤怠管理」を押しましょう。', targets=[click(btn_has('勤怠管理'), label='勤怠管理', wait=1500)])],
        done='モードを選ぶ画面です。「勤怠入力」「有給確認」「承認作業」の3つから選びます。')

chapter('k-ea-input', '自分の勤怠を入力して申請する', ['勤怠入力', '申請', '出勤', '退勤', '始業', '終業'],
        prelude=TO_MODE,
        pages=[dict(say='自分の勤怠を入力するので「勤怠入力」を押しましょう。', targets=[click(btn_has('勤怠入力'), label='勤怠入力', wait=1500)]),
               dict(say='10日の行を押しましょう。', targets=[click(day_row(10), label='10日', wait=1200)]),
               dict(say='始業「08:00」、終業「17:00」を入力して、「申請」を押しましょう。',
                    targets=[fill(START, '08:00', label='始業'), fill(END, '17:00', label='終業'), click(SUBMIT, label='申請', wait=1800)])],
        done='申請できました。自分の勤怠も、担当の承認者が承認します。')

chapter('k-ea-paid', '有給の残り日数を確認する', ['有給', '有休', '残日数', '残り', '有給確認', '年5日', '付与'],
        prelude=TO_MODE,
        pages=[dict(say='「有給確認」を押しましょう。', targets=[click(btn_has('有給確認'), label='有給確認', wait=2000)])],
        done='有給の残り日数、年5日の取得状況、次回の付与日を確認できます。')

# 自分の勤怠の入力まわり(社員コースと同じ章を、若林さん(0005)で。モード選択から入る)
#   社員コースの 03(ポータルから勤怠入力へ)・04(入力して申請)・18(有給確認)は、上の k-ea-mode / k-ea-input / k-ea-paid と同じなので入れない
SKIP_EMP = {'k-ea-e03', 'k-ea-e04', 'k-ea-e18'}


def emp_chapter(cid, *a, **kw):
    if cid not in SKIP_EMP:
        chapter(cid, *a, **kw)


employee_chapters(emp_chapter, 'k-ea-e', NO, 'ea')

chapter('k-ea-to-approve', '承認作業のモードに切り替える', ['承認作業', '承認者モード', '切り替え', 'モード'],
        prelude=TO_MODE,
        pages=[dict(say='担当の社員の勤怠を承認するので「承認作業」を押しましょう。', targets=[click(btn_has('承認作業'), label='承認作業', wait=1500)])],
        done='担当の社員の一覧(承認者モード)が表示されました。')

approver_chapters(chapter, 'k-ea', TO_DASH, 'ea')

chapter('k-ea-back', 'モード選択に戻る', ['戻る', 'モード', 'モード選択', '切り替え'],
        prelude=TO_DASH,
        pages=[dict(say='承認者モードの左上の「＜」を押すと、モードを選ぶ画面に戻ります。押しましょう。',
                    targets=[click(sel('header button:has(svg.lucide-chevron-left)'), label='戻る', wait=1200)])],
        done='モードを選ぶ画面に戻りました。')
