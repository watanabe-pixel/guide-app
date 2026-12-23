"""勤怠アプリの撮影用ダミーデータ(実在の人名・社名は使わない)"""
import json, copy

U_EMP, U_EMP2, U_EMP3, U_APR, U_EA = 'u-emp1', 'u-emp2', 'u-emp3', 'u-apr1', 'u-ea1'
P_EMP, P_EMP2, P_EMP3, P_APR, P_EA = 'p-emp1', 'p-emp2', 'p-emp3', 'p-apr1', 'p-ea1'

CLIENT = 'サンプル建設株式会社'


def prof(pid, uid, no, name, role, email, work='外勤', **kw):
    d = dict(id=pid, auth_id=uid, employee_id=no, name=name, role=role, email=email, company_name=CLIENT,
             work_type=work, password_updated=True, kintai_excluded=False, is_retired=False,
             can_approve_naikin=False, can_approve_genba=False, can_approve_commute=False, is_keihi_admin=False,
             closing_day=None)
    d.update(kw)
    return d


def att(uid, day, st='08:00', en='17:00', status='approved', **kw):
    d = dict(id=f'a-{uid}-{day}', user_id=uid, date=f'2026-12-{day:02d}', start_time=st + ':00' if st else None,
             end_time=en + ':00' if en else None, break_time='01:00:00' if st else None, break_type='通常休憩',
             status_type=None, transfer_date=None, special_holiday=False, status=status, note=None,
             reject_reason=None, box_synced=True, is_transfer_rest=False,
             extra_break1_time=None, extra_break1_type=None, extra_break2_time=None, extra_break2_type=None,
             updated_at=f'2026-12-{day:02d}T18:00:00+09:00', created_at=f'2026-12-{day:02d}T18:00:00+09:00')
    d.update(kw)
    return d


WORKDAYS_BEFORE = [1, 2, 3, 4, 7, 8, 9]


def base():
    profiles = [
        prof(P_EMP, U_EMP, '0001', '仙台 太郎', 'employee', 'taro@example.invalid'),
        prof(P_EMP2, U_EMP2, '0002', '青葉 次郎', 'employee', 'jiro@example.invalid'),
        prof(P_EMP3, U_EMP3, '0003', '泉 三郎', 'employee', 'saburo@example.invalid'),
        prof(P_APR, U_APR, None, '宮城 花子', 'approver', 'abc@de.co.jp', work='内勤'),
        prof(P_EA, U_EA, '0005', '若林 四郎', 'employee_approver', 'shiro@example.invalid'),
    ]
    users = [dict(id=p['auth_id'], email=p['email'], password='pass0000') for p in profiles]
    attendance = []
    for d in WORKDAYS_BEFORE:
        attendance.append(att(P_EMP, d))
    for uid in (P_EMP2, P_EMP3):
        for d in WORKDAYS_BEFORE:
            attendance.append(att(uid, d, status='approved' if d < 7 else 'pending'))
    for d in WORKDAYS_BEFORE:
        attendance.append(att(P_EA, d))
    tables = {
        'profiles': profiles,
        'attendance': attendance,
        'approver_assignments': [dict(employee_id=P_EMP, approver_id=P_APR), dict(employee_id=P_EMP2, approver_id=P_APR),
                                 dict(employee_id=P_EMP3, approver_id=P_APR)],
        'monthly_confirmations': [],
        'app_settings': [dict(key='paid_leave', value=dict(employee_ids=['0001', '0005'], start_date='2026-10-01',
                                                            ignore_file_ids=[], confirm_all=True))],
        'paid_leave_balances': [dict(employee_id=no, name=None, area=None, dept=None, employment_type=None,
                                     hire_date='2022-04-01', base_date='2026-09-30', remain_days=12, planned_days=0,
                                     next_grant_date='2027-04-01', next_grant_days=12, expire_days=0,
                                     duty_grant_date='2026-04-01', duty_end_date='2027-03-31', duty_taken=3,
                                     duty_judge=None, imported_at='2026-10-20T09:00:00+09:00', usage_cutoff='2026-09-30')
                                for no in ('1', '5')],
        'paid_leave_grants': [],
        'paid_leave_changes': [],
        'paid_leave_plans': [],
        'special_leave_notices': [],
    }
    return dict(tables=tables, users=users)


def variant(name):
    db = base()
    t = db['tables']
    # 自分(入力する本人): 社員コースは仙台さん(0001)、社員兼承認者コース(ea_*)は若林さん(0005)
    me_id = P_EA if name.startswith('ea') else P_EMP
    me = next(p for p in t['profiles'] if p['id'] == me_id)
    sub = name.split('_', 1)[1] if '_' in name else ''
    if sub == 'first':
        me['password_updated'] = False
    if sub == 'pending':  # 10日を申請中にしておく
        t['attendance'].append(att(me_id, 10, status='pending', box_synced=False))
    if sub == 'saved':  # 10日を保存だけしておく
        t['attendance'].append(att(me_id, 10, status='', box_synced=False))
    if sub == 'reject':  # 9日が否認
        for a in t['attendance']:
            if a['user_id'] == me_id and a['date'] == '2026-12-09':
                a['status'] = 'rejected'
                a['end_time'] = '18:00:00'
    if sub == 'plan':  # 1月8日に有給予定が入っている
        t['paid_leave_plans'].append(dict(id=f'plan-{me_id}', user_id=me_id, plan_date='2027-01-08', days=1,
                                          base_month='2026-12', created_at='2026-12-01T09:00:00+09:00'))
    if name.endswith('_monthend'):  # 先月(11月)の勤怠があって、月末確認がまだ
        for uid in (P_EMP2, P_EMP3):
            for d in (2, 4, 5, 6, 9, 10, 11, 12, 13, 16, 17, 18, 19, 20, 24, 25, 26, 27, 30):
                a = att(uid, d)
                a['date'] = f'2026-11-{d:02d}'; a['id'] = f'a-{uid}-11-{d}'
                t['attendance'].append(a)
    if name.startswith('ea'):  # 社員兼承認者: 0002/0003 の承認者を若林さんにする
        t['approver_assignments'] = [dict(employee_id=P_EMP2, approver_id=P_EA), dict(employee_id=P_EMP3, approver_id=P_EA)]
    return db


def seed_js(name):
    return 'window.__FAKE_DB__ = ' + json.dumps(variant(name), ensure_ascii=False) + ';'
