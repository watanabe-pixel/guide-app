from courses.ringi_approver import build
from courses.ringi_seed import seed_js, U_GA  # noqa: F401
COURSE = build('ringi_genba_approver', '経費アプリ 現場経費承認者', U_GA, '0201', 'genba', '現場経費精算',
               '明細が日付ごとに並び、その日の勤怠も一緒に出ます。勤怠と合わない日には注意が出ます。')

from courses.ringi_lib import make_chapter, sel, btn_has, click
_ch = make_chapter(COURSE['chapters'])
_ch('ringi_genba_approver-unreject', '差戻しを取り消して承認待ちに戻す', ['差戻し', '取り消し', '取消', '承認待ちに戻す', '戻す', '間違えた', '元に戻す'],
    seed='st_rej_genba',
    prelude=[click(sel('button:has-text("承認") >> nth=0'), wait=800), click(btn_has('承認待ち一覧'), wait=1500)],
    intro='間違えて差戻ししたときは、差戻しを取り消して承認待ちに戻せます。申請者へのメールは送られません。',
    pages=[dict(say='一覧の上の「差戻し済み」を押して、差戻しした申請を表示しましょう。', targets=[click(btn_has('差戻し済み'), label='差戻し済み', wait=1200)]),
           dict(say='差戻しした現場経費精算の右の「確認」を押しましょう。', targets=[click(sel('tr:has-text("差戻し") button:has-text("確認")'), label='確認', wait=2500)]),
           dict(say='「差戻しを取り消す」の「↩ 承認待ちに戻す」を押しましょう。', targets=[click(btn_has('承認待ちに戻す'), label='承認待ちに戻す', wait=3000)])],
    done='承認待ちに戻しました。あらためて内容を確かめて、承認か差戻しをします。')

# ---- ここから: ボタン・チェックを全部練習するための章(現場経費承認者だけのもの) ----
from courses.ringi_lib import fill, btn, vis  # noqa: E402
_TO_LIST = [click(sel('button:has-text("承認") >> nth=0'), wait=800), click(btn_has('承認待ち一覧'), wait=1500)]
_TO_DETAIL = _TO_LIST + [click(sel('tr:has-text("承認待ち") button:has-text("確認")'), wait=2500)]
_TO_FIX = _TO_DETAIL + [click(btn_has('内容を修正'), wait=1500)]
_SEED = 'apv_genba'

_ch('ringi_genba_approver-route', '1日の行程を見る', ['行程', '1日', '移動', 'ルート', '区間', 'つながり'],
    seed=_SEED, prelude=_TO_DETAIL,
    intro='「1日の行程」では、通勤費・業務中交通費・出張費・帰省費を日ごとに自宅からつなげて並べて見られます。',
    pages=[dict(say='右上の「🗺 1日の行程」を押しましょう。', targets=[click(btn_has('1日の行程'), label='1日の行程', wait=1200)]),
           dict(say='12/8 は自宅→A現場→自宅とつながっています。見終わったら「閉じる」を押しましょう。',
                targets=[click(btn('閉じる'), label='閉じる', wait=800)])],
    done='1日の行程を閉じました。')

_ch('ringi_genba_approver-tabs', '種類ごとに明細を見る', ['種類', 'タブ', '業務中交通費', '雑費', '明細', '切り替え'],
    seed=_SEED, prelude=_TO_DETAIL,
    pages=[dict(say='上の種類のボタンを押すと、その種類の明細に切り替わります。「業務中交通費」を押しましょう。',
                targets=[click(sel('button:has-text("業務中交通費") >> nth=0'), label='業務中交通費', wait=800)]),
           dict(say='業務中交通費は0件でした。「通勤費(車のみ)」を押して戻りましょう。',
                targets=[click(sel('button:has-text("通勤費(車のみ)") >> nth=0'), label='通勤費(車のみ)', wait=800)])],
    done='種類ごとに明細を確かめられます。')

_ch('ringi_genba_approver-sort', '明細の並び順を変える', ['並び', '並び替え', '日付', '順番', 'ソート'],
    seed=_SEED, prelude=_TO_DETAIL,
    pages=[dict(say='「並び：日付 ⇅」を押すと、日付の並び順(古い順・新しい順)が入れ替わります。押しましょう。',
                targets=[click(btn_has('並び：'), label='並び：日付', wait=800)])],
    done='並び順が入れ替わりました。もう一度押すと元に戻ります。')

_ch('ringi_genba_approver-exclude', '請求外にチェックを付けて承認する', ['請求外', 'チェック', '客先に請求しない', '請求', '承認'],
    seed=_SEED, prelude=_TO_DETAIL,
    intro='客先に請求しない明細は「請求外」にチェックを付けます。',
    pages=[dict(say='1行目(自宅〜A現場)の右の「請求外」にチェックを入れましょう。',
                targets=[click(vis('.apv-bill input[type=checkbox]', 0), label='請求外', wait=600)]),
           dict(say='下の「承認する」を押しましょう。', targets=[click(sel('button:has-text("承認する")'), label='承認する', wait=4000)])],
    done='請求外の明細を分けて承認しました。')

_ch('ringi_genba_approver-attendance', '勤怠情報を見ながら直す', ['勤怠', '勤怠情報', '出勤', '照らし合わせ', '確認'],
    seed=_SEED, prelude=_TO_FIX,
    pages=[dict(say='内容を直す画面です。右上の「📅 勤怠情報を表示」を押しましょう。',
                targets=[click(btn_has('勤怠情報を表示'), label='勤怠情報を表示', wait=1500)]),
           dict(say='申請者の勤怠(出勤日と時間)が出ました。見終わったら「📅 勤怠情報を閉じる」を押しましょう。',
                targets=[click(btn_has('勤怠情報を閉じる'), label='勤怠情報を閉じる', wait=800)])],
    done='勤怠情報を閉じました。')

_ch('ringi_genba_approver-fix', '承認者が明細を直してから承認する', ['内容を修正', '修正', '直す', '編集', '承認者が直す', '保存して終了'],
    seed=_SEED, prelude=_TO_DETAIL,
    intro='少しの間違いなら、差戻さずに承認者が直してから承認できます。',
    pages=[dict(say='「✏ 内容を修正」を押しましょう。', targets=[click(btn_has('内容を修正'), label='内容を修正', wait=1500)]),
           dict(say='1行目の「✏編集」を押しましょう。', targets=[click(vis('button:has-text("✏編集")', 0), label='✏編集', wait=800)]),
           dict(say='片道距離を「10」に直して、「✅ 上書き保存」を押しましょう。',
                targets=[fill(vis('input[placeholder=km]', 0), '10', label='片道距離'), click(vis('button:has-text("上書き保存")'), label='上書き保存', wait=1500)]),
           dict(say='「✅ 保存して終了」を押しましょう。', targets=[click(btn_has('保存して終了'), label='保存して終了', wait=2500)]),
           dict(say='直した内容で、下の「承認する」を押しましょう。', targets=[click(sel('button:has-text("承認する")'), label='承認する', wait=4000)])],
    done='直した内容で承認しました。')

_ch('ringi_genba_approver-move', '明細を別の種類に移す', ['移動', '種類', '間違い', '移す', '振り替え'],
    seed=_SEED, prelude=_TO_FIX,
    intro='申請者が種類を間違えて入れた明細は、承認者が正しい種類に移せます。',
    pages=[dict(say='2行目(A現場〜自宅)の「📋移動」を押しましょう。', targets=[click(vis('button:has-text("📋移動")', 1), label='📋移動', wait=800)]),
           dict(say='移す先の種類が出ました。「→ 業務中交通費」を押しましょう。', targets=[click(btn_has('→ 業務中交通費'), label='→ 業務中交通費', wait=1200)]),
           dict(say='「✅ 保存して終了」を押しましょう。', targets=[click(btn_has('保存して終了'), label='保存して終了', wait=2500)])],
    done='明細を業務中交通費に移しました。')

_ch('ringi_genba_approver-fix-del', '承認者が明細を消す', ['削除', '消す', '修正', '承認者が直す'],
    seed=_SEED, prelude=_TO_FIX,
    pages=[dict(say='2行目の「削除」を押しましょう。', targets=[click(vis('button:text-is("削除")', 1), label='削除', wait=1000)]),
           dict(say='「✅ 保存して終了」を押しましょう。', targets=[click(btn_has('保存して終了'), label='保存して終了', wait=2500)])],
    done='明細を消して保存しました。')

_ch('ringi_genba_approver-fix-add', '承認者が明細を足す', ['追加', '足す', '修正', '承認者が直す'],
    seed=_SEED, prelude=_TO_FIX,
    pages=[dict(say='下の入力欄に、日付「2026-12-09」、片道距離「12」、出発地「自宅」、到着地「A現場」を入力しましょう。',
                targets=[fill(vis('input[type=date]', 0), '2026-12-09', label='日付'), fill(vis('input[placeholder=km]', 0), '12', label='片道距離'),
                         fill(vis('input[placeholder=出発地]', 0), '自宅', label='出発地'), fill(vis('input[placeholder=到着地]', 0), 'A現場', label='到着地')]),
           dict(say='「追加」を押しましょう。', targets=[click(vis('button:text-is("追加")'), label='追加', wait=1200)]),
           dict(say='「✅ 保存して終了」を押しましょう。', targets=[click(btn_has('保存して終了'), label='保存して終了', wait=2500)])],
    done='明細を足して保存しました。')

_ch('ringi_genba_approver-fix-save', '直している途中で一時保存する', ['一時保存', '保存', '途中', 'あとで'],
    seed=_SEED, prelude=_TO_FIX,
    pages=[dict(say='1行目の「✏編集」を押しましょう。', targets=[click(vis('button:has-text("✏編集")', 0), label='✏編集', wait=800)]),
           dict(say='片道距離を「10」に直して、「✅ 上書き保存」を押しましょう。',
                targets=[fill(vis('input[placeholder=km]', 0), '10', label='片道距離'), click(vis('button:has-text("上書き保存")'), label='上書き保存', wait=1500)]),
           dict(say='続きはあとでするので「💾 一時保存」を押しましょう。', targets=[click(btn_has('一時保存'), label='一時保存', wait=2000)])],
    done='直した内容を一時保存しました。')

_ch('ringi_genba_approver-fix-cancel', '直すのをやめる', ['キャンセル', 'やめる', '修正', '直さない'],
    seed=_SEED, prelude=_TO_FIX,
    pages=[dict(say='直さないで戻るときは「キャンセル」を押します。押しましょう。', targets=[click(vis('button:text-is("キャンセル")'), label='キャンセル', wait=1500)])],
    done='直さずに、確認の画面に戻りました。')
