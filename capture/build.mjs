// 勤怠・経費アプリのソースを、偽 Supabase につないでブラウザ用に組み立てる
//   KINTAI_DIR / RINGI_DIR: 各アプリのリポジトリの場所(既定は guide の隣の _apps/ の下)
import * as esbuild from 'esbuild';
import path from 'path';
import fs from 'fs';
import { execFileSync } from 'child_process';
import { createRequire } from 'module';

const HERE = path.dirname(new URL(import.meta.url).pathname);
const K = path.resolve(process.env.KINTAI_DIR || path.join(HERE, '../../_apps/kintai-app'));
const R = path.resolve(process.env.RINGI_DIR || path.join(HERE, '../../_apps/ringi-app'));
const FAKE = path.join(HERE, 'fake/supabase.js');

function res(p) {
  for (const e of ['', '.tsx', '.ts', '.jsx', '.js']) if (fs.existsSync(p + e) && fs.statSync(p + e).isFile()) return p + e;
  throw new Error('not found ' + p);
}
const alias = (root, prefix) => ({
  name: 'alias',
  setup(b) {
    b.onResolve({ filter: /^@supabase\/supabase-js$/ }, () => ({ path: FAKE }));
    b.onResolve({ filter: new RegExp('^' + prefix + '/') }, (a) => ({ path: res(a.path.replace(prefix + '/', root + '/')) }));
    b.onResolve({ filter: /^@\// }, (a) => ({ path: res(a.path.replace('@/', root + '/')) }));
    // React は1つだけにする(入口とアプリが別々の React を読むとフックが壊れる)
    const base = fs.existsSync(path.join(root, 'node_modules/react')) ? root : HERE;
    const req = createRequire(path.join(base, 'package.json'));
    b.onResolve({ filter: /^react(-dom)?(\/.*)?$/ }, (a) => ({ path: req.resolve(a.path) }));
  },
});
// アプリ側に node_modules があればそちらの版を使い、無ければ capture/node_modules を使う
const nodePaths = (root) => [path.join(root, 'node_modules'), path.join(HERE, 'node_modules')];

for (const [name, root] of [['kintai', K], ['ringi', R]]) if (!fs.existsSync(root)) throw new Error(`${name} のソースが見つかりません: ${root}`);

await esbuild.build({
  entryPoints: [path.join(HERE, 'entry/kintai.tsx')], bundle: true, outfile: path.join(HERE, 'site/kintai/app.js'), format: 'iife', jsx: 'automatic',
  plugins: [alias(K, '@kintai')], nodePaths: nodePaths(K), logLevel: 'warning',
  define: { 'process.env.NODE_ENV': '"production"', 'process.env.NEXT_PUBLIC_RINGI_URL': '"http://127.0.0.1:8711/index.html"',
    'process.env.NEXT_PUBLIC_SUPABASE_URL': '"x"', 'process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY': '"x"' },
});
await esbuild.build({
  entryPoints: [path.join(HERE, 'entry/ringi.jsx')], bundle: true, outfile: path.join(HERE, 'site/ringi/app.js'), format: 'iife', jsx: 'automatic',
  loader: { '.js': 'jsx' }, plugins: [alias(R, '@ringi')], nodePaths: nodePaths(R), logLevel: 'warning',
  define: { 'process.env.NODE_ENV': '"production"', 'process.env.NEXT_PUBLIC_KINTAI_URL': '"http://127.0.0.1:8721/index.html"',
    'process.env.NEXT_PUBLIC_SUPABASE_URL': '"x"', 'process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY': '"x"' },
});
fs.copyFileSync(path.join(R, 'app/globals.css'), path.join(HERE, 'site/ringi/globals.css'));
// 勤怠の Tailwind はアプリ自身の設定で組み立てる(content のパスはアプリの場所から数える)
const tw = [path.join(K, 'node_modules/.bin/tailwindcss'), path.join(HERE, 'node_modules/.bin/tailwindcss')].find((p) => fs.existsSync(p));
const twConf = ['tailwind.config.ts', 'tailwind.config.js', 'tailwind.config.mjs'].map((f) => path.join(K, f)).find((p) => fs.existsSync(p));
execFileSync(tw, ['-c', twConf, '-i', path.join(K, 'app/globals.css'), '-o', path.join(HERE, 'site/kintai/app.css'), '--minify'], { cwd: K, stdio: 'inherit' });
console.log('built kintai:', K, ' ringi:', R);
