"""勤怠シナリオ用の部品(操作対象の探し方と、よく使う前段の操作)"""


def sel(s, **kw):
    return dict(sel=s, **kw)


def js(s, **kw):
    return dict(js=s, **kw)


def click(target, **kw):
    return dict(target, type='click', **kw)


def fill(target, value, **kw):
    return dict(target, type='fill', value=value, **kw)


def select(target, value, **kw):
    return dict(target, type='select', value=value, **kw)


def btn(text):
    return sel(f'button:text-is("{text}")')


def btn_has(text):
    return sel(f'button:has-text("{text}")')


def by_label(label, tag='input'):
    return js(f"() => {{ const l = [...document.querySelectorAll('label')].find(l => l.textContent.trim() === {label!r}); return l && (l.nextElementSibling?.matches('{tag}') ? l.nextElementSibling : l.parentElement.querySelector('{tag}')); }}")


def day_row(n):
    return js(f"() => [...document.querySelectorAll('div.cursor-pointer')].find(d => (d.querySelector('.w-10')?.firstChild?.textContent || '').trim() === '{n}')")


LOGIN_ID = sel('input[type=text]')
LOGIN_PW = sel('input[type=password]')
LOGIN_BTN = btn('ログイン')
START = by_label('始業')
END = by_label('終業')
BREAK = js("() => [...document.querySelectorAll('label')].find(l => l.textContent.includes('休憩時間'))?.nextElementSibling.querySelector('input')")
BREAK_TYPE = js("() => [...document.querySelectorAll('label')].find(l => l.textContent.includes('休憩時間'))?.nextElementSibling.querySelector('select')")
EXTRA1_TIME = js("() => [...document.querySelectorAll('label')].find(l => l.textContent.includes('休憩時間'))?.parentElement.querySelectorAll(':scope > div.flex')[1]?.querySelector('input')")
EXTRA1_TYPE = js("() => [...document.querySelectorAll('label')].find(l => l.textContent.includes('休憩時間'))?.parentElement.querySelectorAll(':scope > div.flex')[1]?.querySelector('select')")
SPECIAL = sel('label:has-text("特殊法定外休日判定") input')
STATUS = js("() => [...document.querySelectorAll('h2')].find(h => h.textContent.includes('ステータス・申請区分'))?.parentElement.querySelector('select')")
TRANSFER_DATE = by_label('振替先日付')
NOTE = sel('textarea')
SUBMIT = btn('申請')
SAVE = btn('保存')
RESET = btn('リセット')
MONTH_PREV = js("() => [...document.querySelectorAll('header span')].find(s => /年\\s*\\d+月/.test(s.textContent))?.previousElementSibling")
MONTH_NEXT = js("() => [...document.querySelectorAll('header span')].find(s => /年\\s*\\d+月/.test(s.textContent))?.nextElementSibling")


def login(no='0001', pw='pass0000'):
    return [fill(LOGIN_ID, no), fill(LOGIN_PW, pw), click(LOGIN_BTN, wait=1500)]


def to_list(no='0001'):
    return login(no) + [click(btn_has('勤怠管理'), wait=1200), click(btn_has('勤怠入力'), wait=1500)]


def to_detail(day, no='0001'):
    return to_list(no) + [click(day_row(day), wait=1200)]


def cal_day(month_label, n):
    return js(f"() => {{ const p = [...document.querySelectorAll('p')].find(p => p.textContent.trim() === {month_label!r}); return p && [...p.nextElementSibling.querySelectorAll('button')].find(b => b.textContent.trim() === '{n}'); }}")


def day_check(n):
    return js(f"() => {{ const d = [...document.querySelectorAll('div.cursor-pointer')].find(d => (d.querySelector('.w-10')?.firstChild?.textContent || '').trim() === '{n}'); return d && d.parentElement.querySelector('input[type=checkbox]'); }}")


def emp_card(name):
    return js(f"() => [...document.querySelectorAll('div.cursor-pointer')].find(d => d.querySelector('p')?.textContent.trim() === {name!r})")


def approver_chapters(chapter, prefix, to_dash, who):
    """承認の章(客先承認者と社員兼承認者で共通)。to_dash は承認者モードの一覧までの前段の操作"""
    chapter(f'{prefix}-approve', '1日分を確認して承認する', ['承認', '確認', '承認待ち', 'OK', '許可'],
            seed=who, prelude=to_dash,
            pages=[dict(say='承認作業を行う社員の一覧です。「承認待ち」が付いている「青葉 次郎」さんを押しましょう。',
                        targets=[click(emp_card('青葉 次郎'), label='青葉 次郎', wait=1500)]),
                   dict(say='青葉さんの勤怠です。「申」(申請中)が付いている9日の行を押しましょう。',
                        targets=[click(day_row(9), label='9日', wait=1200)]),
                   dict(say='申請の内容です(承認者は内容を変えられません)。内容が正しければ「承認」を押しましょう。',
                        targets=[click(btn('承認'), label='承認', wait=1800)])],
            done='承認できました。9日の行が「承」になります。')
    chapter(f'{prefix}-reject', '申請を否認する', ['否認', '差戻し', '差し戻し', '却下', 'NG', '間違い'],
            seed=who, prelude=to_dash,
            pages=[dict(say='「青葉 次郎」さんを押しましょう。', targets=[click(emp_card('青葉 次郎'), label='青葉 次郎', wait=1500)]),
                   dict(say='9日の行を押しましょう。', targets=[click(day_row(9), label='9日', wait=1200)]),
                   dict(say='内容に間違いがあるときは「否認」を押します。押しましょう。',
                        note='否認すると社員の画面に「差戻し」と出て、社員が直して申請し直します。理由は本人や担当営業に伝えてください。',
                        targets=[click(btn('否認'), label='否認', wait=1800)])],
            done='否認しました。9日の行が「否」になります。')
    chapter(f'{prefix}-bulk', 'まとめて承認する', ['まとめて', '一括', '一括承認', '複数', 'チェック', '承認'],
            seed=who, prelude=to_dash,
            pages=[dict(say='「青葉 次郎」さんを押しましょう。', targets=[click(emp_card('青葉 次郎'), label='青葉 次郎', wait=1500)]),
                   dict(say='申請中の日には左にチェック欄があります。7日・8日・9日のチェック欄を押しましょう。',
                        targets=[click(day_check(7), label='7日', wait=300), click(day_check(8), label='8日', wait=300),
                                 click(day_check(9), label='9日', wait=600)]),
                   dict(say='下に出たボタン「3件をまとめて承認」を押しましょう。',
                        targets=[click(btn_has('件をまとめて承認'), label='まとめて承認', wait=2200)])],
            done='3日分をまとめて承認できました。')
    chapter(f'{prefix}-monthend', '月末の確認(確定)をする', ['月末', '確定', '締め', '月次', '確認', 'チェック', '月末確認'],
            seed=who + '_monthend', prelude=to_dash,
            intro='月が変わったら、前の月の勤怠に間違いがないかを確認して「確定」します。',
            pages=[dict(say='「月末確認が未完了です」と出ています。「青葉 次郎」さんを押しましょう。',
                        targets=[click(emp_card('青葉 次郎'), label='青葉 次郎', wait=1500)]),
                   dict(say='確認がまだの11月の勤怠が開きました。一番下の「上記の勤怠に間違いがないことを確認する」にチェックを入れましょう。',
                        targets=[click(sel('label:has-text("上記の勤怠に間違いがないことを確認する") input'), label='確認のチェック', wait=600)]),
                   dict(say='「確定」ボタンが出ました。押しましょう。', targets=[click(btn_has('確定'), label='確定', wait=1800)])],
            done='11月の勤怠を確定しました。「✓ 確定済み」と出ます。')
    chapter(f'{prefix}-pdf', '今月の勤怠をPDFで見る', ['PDF', '印刷', '勤怠表', '出力', 'ダウンロード', '今月'],
            seed=who, prelude=to_dash,
            pages=[dict(say='「青葉 次郎」さんを押しましょう。', targets=[click(emp_card('青葉 次郎'), label='青葉 次郎', wait=1500)]),
                   dict(say='勤怠の一番下にある「今月の勤怠PDF」を押しましょう。',
                        targets=[click(btn_has('今月の勤怠PDF'), label='今月の勤怠PDF', wait=1500)])],
            done='別のタブに今月の勤怠表が開きます。そこから印刷や保存ができます。')
    chapter(f'{prefix}-day-back', '1日分の画面から戻る', ['戻る', '一覧', 'カレンダー', '閉じる'],
            seed=who, prelude=to_dash,
            pages=[dict(say='「青葉 次郎」さんを押しましょう。', targets=[click(emp_card('青葉 次郎'), label='青葉 次郎', wait=1500)]),
                   dict(say='9日の行を押しましょう。', targets=[click(day_row(9), label='9日', wait=1200)]),
                   dict(say='承認しないで戻るときは、左上の「戻る」を押します。押しましょう。',
                        targets=[click(sel('button:has-text("戻る")'), label='戻る', wait=1000)])],
            done='青葉さんの勤怠の一覧に戻りました。9日は申請中のままです。')
    chapter(f'{prefix}-emp-back', '社員の一覧に戻る', ['戻る', '社員一覧', '一覧', '別の社員'],
            seed=who, prelude=to_dash,
            pages=[dict(say='「青葉 次郎」さんを押しましょう。', targets=[click(emp_card('青葉 次郎'), label='青葉 次郎', wait=1500)]),
                   dict(say='ほかの社員を見るときは、左上の「＜」を押して社員の一覧に戻ります。押しましょう。',
                        targets=[click(sel('header button:has(svg.lucide-chevron-left)'), label='＜', wait=1200)])],
            done='担当の社員の一覧に戻りました。')
