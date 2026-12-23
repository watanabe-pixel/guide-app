// 撮影用の偽API(勤怠)。DB は撮影スクリプトが window.__FAKE_DB__ に入れる
(function(){
  const db = () => window.__FAKE_DB__;
  const prof = (pred) => db().tables.profiles.find(pred);
  window.__FAKE_API__ = {
    '/api/login': (b) => {
      const id = String(b.id || '').trim();
      const p = prof((r) => r.employee_id === id || String(r.email).toLowerCase() === id.toLowerCase());
      const u = p && db().users.find((x) => x.id === p.auth_id);
      if (!u || u.password !== b.password) return { status: 401, json: { error: 'IDまたはパスワードが違います' } };
      return { json: { access_token: 'fake-access-' + u.id, refresh_token: 'fake-refresh-' + u.id } };
    },
    '/api/update_password': (b) => {
      const s = JSON.parse(sessionStorage.getItem('__fake_session') || 'null');
      const p = s && prof((r) => r.auth_id === s.user.id);
      if (p) p.password_updated = true;
      const u = s && db().users.find((x) => x.id === s.user.id); if (u) u.password = b.password || b.newPassword;
      return { json: { ok: true } };
    },
    '/api/notice_read': () => ({ json: { show: false } }),
    '/api/send_email': () => ({ json: { ok: true } }),
    '/api/sync/lock': () => ({ json: { ok: true, acquired: true } }),
    '/api/sync_to_box': () => ({ json: { ok: true } }),
    '/api/sync_box': () => ({ json: { ok: true } }),
    '/api/generate_pdf': () => ({ json: {} }),
  };
})();
