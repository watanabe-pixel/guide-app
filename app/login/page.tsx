// 学習者は管理者から届いたリンクで入る。ここはリンクの期限切れ・未登録のときに来る画面
export default function LoginPage({ searchParams }: { searchParams: { e?: string } }) {
  const msg: { [k: string]: string } = {
    expired: '学習の期限が過ぎています。続けて学習するときは、担当者に連絡してください。',
    link: 'リンクの有効期限が切れているか、すでに使われたリンクです。担当者に新しいリンクの発行を依頼してください。',
    notfound: 'このメールアドレスは登録されていません。担当者にお問い合わせください。',
    sso: '勤怠アプリからガイドに入れませんでした。勤怠アプリに戻って、もう一度「操作ガイド」を押してください。',
    sso_expired: '時間がたったか、すでに使われた入口です。勤怠アプリに戻って、もう一度「操作ガイド」を押してください。',
    sso_nocourse: 'あなたの権限で見られるガイドがありません。担当者にお問い合わせください。',
  };
  return (
    <div className="min-h-screen bg-ink-950 flex items-center justify-center p-5">
      <div className="w-full max-w-sm rounded-2xl bg-ink-900 border border-white/10 p-6 shadow-2xl">
        <p className="text-[11px] text-gold-400 font-bold tracking-widest">株式会社オンサイト</p>
        <h1 className="text-xl font-bold mt-1">勤怠・経費アプリ 操作ガイド</h1>
        {searchParams.e && msg[searchParams.e] && (
          <p className="mt-4 text-sm leading-relaxed bg-red-500/15 ring-1 ring-red-400/40 rounded-xl px-3 py-2.5 text-white">{msg[searchParams.e]}</p>
        )}
        <p className="mt-4 text-sm leading-relaxed text-gray-200">勤怠アプリにログインできる人は、勤怠アプリの「📘 操作ガイド」から入れます。</p>
        <p className="mt-2 text-sm leading-relaxed text-gray-200">勤怠アプリのアカウントがまだ無い人は、担当者から届いたリンクを開くとガイドが始まります。</p>
        <a href="https://kintai.on-s.co.jp/" className="mt-4 block text-center rounded-xl bg-gold-400 text-ink-950 font-bold py-2.5">勤怠アプリを開く</a>
      </div>
    </div>
  );
}
