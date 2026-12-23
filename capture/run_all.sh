#!/usr/bin/env bash
# 操作ガイドの全コースを撮り直して、guide の content/ を入れ替える
#   1. 勤怠・経費アプリのソースを組み立てる(build.mjs)
#   2. 承認者コース用の申請データを、本物の画面の操作で作る(gen_requests / gen_states)
#   3. 全コースを撮る(engine.py)。1章でも止まったら content/ は入れ替えずに失敗で終わる
#   4. content/ を入れ替える
# 使う環境変数: KINTAI_DIR / RINGI_DIR(各アプリのソースの場所)
set -u
cd "$(dirname "$0")"
HERE="$(pwd)"
export GUIDE_OUT="$HERE/out_guide"
rm -rf "$GUIDE_OUT" courses/data
mkdir -p "$GUIDE_OUT" courses/data

echo "== 1. 組み立て"
node build.mjs || exit 1

echo "== 2. 申請データ"
python3 gen_requests.py || { echo "申請データ(gen_requests)で止まりました" >> "$GUIDE_OUT/_failures.txt"; exit 1; }
gs() { python3 gen_states.py "$@" || { echo "申請データ(gen_states $1)で止まりました" >> "$GUIDE_OUT/_failures.txt"; exit 1; }; }
gs rej_genba   apv_genba   u-ga1 keihi courses.ringi_genba_approver   ringi_genba_approver-reject
gs rej_kobarai apv_kobarai u-nk1 keihi courses.ringi_kobarai_approver ringi_kobarai_approver-reject
gs rej_commute apv_commute u-cm1 keihi courses.ringi_commute_approver ringi_commute_approver-reject
gs rej_ringi   apv_ringi   u-nk1 keihi courses.ringi_ringi_approver   ringi_ringi_approver-reject
gs ok_ringi    apv_ringi   u-nk1 keihi courses.ringi_ringi_approver   ringi_ringi_approver-approve
gs rep_ringi   st_ok_ringi u-off1 keihi courses.ringi_ringi rg-report 2026-12-21T09:00:00+09:00
gs rep_rej_ringi st_rep_ringi u-nk1 keihi courses.ringi_ringi_approver ringi_ringi_approver-report-reject 2026-12-21T09:00:00+09:00

echo "== 3. 撮影"
FAIL=0
for c in kintai_employee kintai_approver kintai_emp_approver \
         ringi_genba ringi_kobarai ringi_commute ringi_ringi \
         ringi_genba_approver ringi_kobarai_approver ringi_commute_approver ringi_ringi_approver; do
  python3 engine.py "courses.$c" || FAIL=1
done
if [ "$FAIL" = 1 ] || [ -s "$GUIDE_OUT/_failures.txt" ]; then
  echo "== 撮影が止まった章があります(content/ は入れ替えません)"
  cat "$GUIDE_OUT/_failures.txt"
  exit 1
fi

echo "== 4. content/ を入れ替え"
CONTENT="$HERE/../content"
rm -rf "$CONTENT"
mkdir -p "$CONTENT"
cp -r "$GUIDE_OUT"/* "$CONTENT"/
echo "完了: $(ls "$CONTENT"/*.json | wc -l) コース"
