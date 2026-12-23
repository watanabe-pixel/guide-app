from courses.ringi_approver import build
from courses.ringi_seed import seed_js, U_CM  # noqa: F401
COURSE = build('ringi_commute_approver', '経費アプリ 内勤 通勤費承認者', U_CM, '0203', 'commute', '通勤費',
               '通勤費の明細と領収書を確かめます。')
