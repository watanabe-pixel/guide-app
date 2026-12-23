from courses.ringi_approver import build
from courses.ringi_seed import seed_js, U_NK  # noqa: F401
COURSE = build('ringi_kobarai_approver', '経費アプリ 内勤 小払い承認者', U_NK, '0202', 'kobarai', '小払い',
               '小払いの明細と領収書を確かめます。')
