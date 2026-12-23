"""経費アプリの撮影用ダミーデータ(勤怠のダミーデータに経費の人と設定を足す。実在の人名は使わない)
ガイドの社員は新しい入力画面(app_settings の new_input_ui_* 4つ)に入れておく"""
import json
from courses import kintai_seed as K

P_OFF, U_OFF = 'p-off1', 'u-off1'      # 内勤社員
P_GA, U_GA = 'p-ga1', 'u-ga1'          # 現場経費承認者
P_NK, U_NK = 'p-nk1', 'u-nk1'          # 内勤の承認者(小払い・稟議)
P_CM, U_CM = 'p-cm1', 'u-cm1'          # 通勤費承認者

NEW_UI_EMPS = ['0001', '0101']
NEW_APV_EMPS = ['0201']  # 現場経費の承認詳細の新しい画面(本番の 5001 と同じ扱い)


def base():
    db = K.base()
    t = db['tables']
    extra = [
        K.prof(P_OFF, U_OFF, '0101', '長町 一郎', 'employee', 'ichiro@example.invalid', work='内勤', company_name='株式会社オンサイト', branch='本社'),
        K.prof(P_GA, U_GA, '0201', '榴岡 明', 'employee', 'akira@example.invalid', work='内勤', company_name='株式会社オンサイト', branch='本社'),
        K.prof(P_NK, U_NK, '0202', '五橋 誠', 'employee', 'makoto@example.invalid', work='内勤', company_name='株式会社オンサイト', branch='本社',
               can_approve_naikin=True),
        K.prof(P_CM, U_CM, '0203', '八幡 恵', 'employee', 'megumi@example.invalid', work='内勤', company_name='株式会社オンサイト', branch='本社',
               can_approve_commute=True),
    ]
    t['profiles'] += extra
    db['users'] += [dict(id=p['auth_id'], email=p['email'], password='pass0000') for p in extra]
    for p in t['profiles']:
        p.setdefault('branch', '')
    settings = t['app_settings']
    settings += [
        dict(key='genba_approver_id', value=dict(user_id=P_GA, ids=[P_GA])),
        dict(key='keihi_viewers', value=dict(ids=[])),
        dict(key='genba_keihi_viewers', value=dict(ids=[])),
        dict(key='new_input_ui_employees', value=dict(employee_ids=NEW_UI_EMPS)),
        dict(key='new_input_ui_kobarai_employees', value=dict(employee_ids=NEW_UI_EMPS)),
        dict(key='new_input_ui_commute_employees', value=dict(employee_ids=NEW_UI_EMPS)),
        dict(key='new_input_ui_ringi_employees', value=dict(employee_ids=NEW_UI_EMPS)),
        dict(key='new_approver_ui_employees', value=dict(employee_ids=NEW_APV_EMPS)),
    ]
    t.setdefault('approval_requests', [])
    t.setdefault('approval_actions', [])
    t.setdefault('admin_audit_logs', [])
    t.setdefault('orphan_files', [])
    return db


VARIANTS = {}  # name -> function(db) で上書きする(承認者コースの申請データなど)


def _commute(db):
    # 内勤の通勤費の承認者は genba_approver_id のメイン(user_id)。通勤費のコースでは通勤費承認者(八幡 恵)をメインにする
    for s in db['tables']['app_settings']:
        if s['key'] == 'genba_approver_id':
            s['value'] = dict(user_id=P_CM, ids=[P_CM])


VARIANTS['commute'] = _commute


def _state(name, commute=False):
    # data/states.json: 本物の画面で操作したあとの申請データ(差戻し済み・承認済み・報告待ちなど)
    import os
    def fn(db):
        if commute:
            _commute(db)
        st = json.load(open(os.path.join(os.path.dirname(__file__), 'data', 'states.json'), encoding='utf-8'))[name]
        db['tables']['approval_requests'] = st['approval_requests']
        db['tables']['approval_actions'] = st['approval_actions']
    return fn


def variant(name):
    if name.startswith('st_') and name not in VARIANTS:
        VARIANTS[name] = _state(name[3:], commute='commute' in name)
    db = base()
    fn = VARIANTS.get(name)
    if fn:
        fn(db)
    return db


def seed_js(name):
    return 'window.__FAKE_DB__ = ' + json.dumps(variant(name), ensure_ascii=False) + ';'


def _with_requests(kind, commute=False):
    import os
    path = os.path.join(os.path.dirname(__file__), 'data', 'requests.json')
    def fn(db):
        if commute:
            _commute(db)
        data = json.load(open(path, encoding='utf-8'))[kind]
        db['tables']['approval_requests'] = data['approval_requests']
        db['tables']['approval_actions'] = data['approval_actions']
    return fn


for _k in ('genba', 'kobarai', 'ringi'):
    VARIANTS['apv_' + _k] = _with_requests(_k)
VARIANTS['apv_commute'] = _with_requests('commute', commute=True)
