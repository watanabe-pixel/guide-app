import type { Metadata, Viewport } from 'next';
import './globals.css';

export const metadata: Metadata = { title: '勤怠・経費アプリ 操作ガイド', description: '株式会社オンサイト' };
export const viewport: Viewport = { width: 'device-width', initialScale: 1, themeColor: '#0b1220' };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ja">
      <body>{children}</body>
    </html>
  );
}
