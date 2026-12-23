// 撮影用の偽API(経費)。DB は撮影スクリプトが window.__FAKE_DB__ に入れる
(function(){
  const db = () => window.__FAKE_DB__;
  const prof = (pred) => db().tables.profiles.find(pred);
  const ok = (extra) => ({ json: Object.assign({ success: true, ok: true }, extra || {}) });
  let seq = 0;
  window.__FAKE_API__ = {
    '/api/login': (b) => {
      const id = String(b.id || '').trim();
      const p = prof((r) => r.employee_id === id || String(r.email).toLowerCase() === id.toLowerCase());
      const u = p && db().users.find((x) => x.id === p.auth_id);
      if (!u || u.password !== b.password) return { status: 401, json: { error: 'IDまたはパスワードが違います' } };
      return { json: { access_token: 'fake-access-' + u.id, refresh_token: 'fake-refresh-' + u.id } };
    },
    // 領収書の読み取り: 撮影スクリプトが window.__OCR_QUEUE__ に結果を積んでおく
    '/api/ocr': () => {
      const q = (window.__OCR_QUEUE__ = window.__OCR_QUEUE__ || []);
      const r = q.length ? q.shift() : { date: '2026/12/08', vendor: 'サンプルパーキング', amount: 800, items: '駐車場代' };
      const d = r.date.replace(/\//g, '');
      return ok({ date: r.date, vendor: r.vendor, amount: r.amount, items: r.items || '', invoice_number: 'なし', multi_day: false,
        fileName: `r${d}${r.vendor}_${r.amount}a`, isOverdue: false });
    },
    '/api/ringi/upload-receipt-temp': () => { seq++; return ok({ boxFileId: 'box-' + seq, fileName: `_tmp_${seq}.jpg`, tempBase: `_tmp_${seq}`, folder: '_処理中' }); },
    '/api/ringi/rename-draft-file': (b) => {
      const r = { newFileName: b && b.newFileName, moved: true, folder: '7期/202612' };
      // その他書類(見積書など)の名前の直し: 本物は success と newFileNameFinal(拡張子つき・連番つき)を返す
      if (b && b.kind === 'other_document') {
        const n = String(b.newFileName || '');
        Object.assign(r, { success: true, newFileNameFinal: /\.[a-z0-9]+$/i.test(n) ? n : n + 'a.pdf' });
      }
      return ok(r);
    },
    // 見積書などの書類の読み取り: 撮影スクリプトが window.__DOC_OCR_QUEUE__ に結果を積んでおく(無ければ下の見本)
    '/api/ringi/ocr-other-document': () => {
      const q = (window.__DOC_OCR_QUEUE__ = window.__DOC_OCR_QUEUE__ || []);
      const r = q.length ? q.shift() : { party_name: 'サンプル商事', doc_date: '2026-12-08', amount: 45000 };
      return ok(Object.assign({ confidence: 'high' }, r));
    },
    '/api/ringi/upload-other-document': (b) => {
      seq++;
      // 本物の名前の付け方(lib/ringi/other-document-types の buildBaseFileName)に合わせる。rss/ms は {種別}{日付}{申請者名}
      let meta = {}; try { meta = JSON.parse(b && typeof b.get === 'function' ? b.get('meta') : '{}') || {}; } catch (e) { meta = {}; }
      const g = (k) => meta[k] || '';
      const t = g('docType'); const d = String(g('docDate') || '2026-12-10').replace(/-/g, '');
      const who = String(g('applicantName') || '').replace(/\s/g, '');
      const base = t ? ((t === 'rss' || t === 'ms') ? `${t}${d}${who}` : `${t}${d}${g('partyName')}${Math.floor(Number(g('amount')) || 0)}`) : `doc_${seq}`;
      return ok({ boxFileId: 'box-od-' + seq, fileName: `${base}a.pdf`, id: 9000 + seq });
    },
    '/api/get-ringi-number': () => { seq++; return ok({ number: `R7-12-${String(100 + seq)}`, ringi_number: `R7-12-${String(100 + seq)}` }); },
    // 申請者の勤怠(勤怠アプリと同じダミーデータ)
    '/api/get-applicant-attendance': (b) => {
      const reqs = db().tables.approval_requests || [];
      const r = reqs.find((x) => x.id === (b && b.requestId));
      const ids = new Set([b && b.requesterId, r && r.applicant_id].filter(Boolean));
      (db().tables.profiles || []).forEach((p) => { if (ids.has(p.auth_id) || ids.has(p.id)) { ids.add(p.id); ids.add(p.auth_id); } });
      return ok({ attendance: (db().tables.attendance || []).filter((a) => ids.has(a.user_id)) });
    },
    '/api/send-mail': () => ok(),
  };
  // 上に無い /api/* は fake/fetch.js が {ok:true} を返す。成功を見る画面のために success も付ける
  window.__FAKE_API_DEFAULT__ = () => ok();
})();
