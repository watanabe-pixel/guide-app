// 逆引き検索(一覧画面の検索欄)。章のタイトルと関連ワードを対象に、表記ゆれをそろえて部分一致で探す(2026-12-24)
//   そろえ方は2段(検索する言葉と、探される側の両方に同じことをする。どちらかの段で含まれていれば当たり):
//     基本(baseNorm): 全角英数 → 半角、カタカナ → ひらがな、大文字 → 小文字、空白を除く、
//                     ヶ/ヵ/カ → か(2ヶ月・2カ月・2か月を同じにする)、漢数字の一〜十 → 数字(二か月 → 2か月)
//     ゆるめ(looseNorm): 基本 + 漢字のすぐ後の送りがなを除く(取り消し → 取消、差し戻し → 差戻、振り替え → 振替、消す → 消)
//   言いかえ(SYNONYMS): 同じ組のどれで探しても、組の全部で探したことにする(有休 → 有給・有休・年休)。基本・ゆるめのどちらで含んでいても言いかえる
//   空白・読点で区切ると、全部の言葉を含む章を出す(例: 「有給 半日」)
//   区切りの無い1語のときは、前の検索(タイトル・関連ワードと部分一致、関連ワードが検索語に含まれる場合も当たり)で当たる章もそのまま当たる
//   (区切りのある複数語のときは、全部の言葉を含む章だけ。前のやり方だと「有給 半日」で有給の章が全部出てしまうため)
export type SearchItem = { title: string; keywords: string[] };

const SYNONYMS: string[][] = [
  ['有給', '有休', '年休'],
  ['振替', '振休'],
  ['領収書', 'れしーと'],
  ['取消', 'キャンセル', '削除', '消す'],
];

const KANJI_NUM: { [k: string]: string } = { '一': '1', '二': '2', '三': '3', '四': '4', '五': '5', '六': '6', '七': '7', '八': '8', '九': '9', '十': '10' };
const OKURI_RE = /([\u4e00-\u9fff々])[りしえちきけわつてみすくるうむぶぐぬ]/g;

// 前の検索と同じそろえ方(全角英数 → 半角、カタカナ → ひらがな、小文字、空白を除く)
const oldNorm = (s: string) => String(s || '').replace(/[！-～]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xfee0))
  .replace(/[ァ-ン]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0x60)).toLowerCase().replace(/\s+/g, '');

export function baseNorm(s: string) {
  return oldNorm(String(s || '').replace(/[ヶヵ]/g, 'か')).replace(/[一二三四五六七八九十]/g, (c) => KANJI_NUM[c]);
}
export function looseNorm(s: string) {
  let t = baseNorm(s), prev = '';
  while (prev !== t) { prev = t; t = t.replace(OKURI_RE, '$1'); } // 送りがなが続く場合(確認して → 確認)もすべて除く
  return t;
}

type Form = { b: string; l: string };
const form = (s: string): Form => ({ b: baseNorm(s), l: looseNorm(s) });
const NORM_SYN = SYNONYMS.map((g) => g.map(form));

// 1つの言葉 → 言いかえを含めた候補
function variants(token: string): Form[] {
  const f = form(token);
  const out = new Map<string, Form>([[f.b + '|' + f.l, f]]);
  const add = (x: Form) => out.set(x.b + '|' + x.l, x);
  for (const g of NORM_SYN) for (const m of g) {
    if (m.b && f.b.includes(m.b)) for (const v of g) add(form(f.b.split(m.b).join(v.b)));
    if (m.l && f.l.includes(m.l)) for (const v of g) { const t = f.l.split(m.l).join(v.l); add({ b: t, l: t }); } // 送りがなを除いた形どうしで言いかえ(取り消す → 削除 など)
  }
  return [...out.values()];
}

export type ParsedQuery = { raw: string; tokens: Form[][] };
// 検索欄の文字 → 言葉ごとの候補。空なら tokens が []
export function parseQuery(q: string): ParsedQuery {
  const tokens = String(q || '').split(/[\s　、,，・]+/).filter((t) => baseNorm(t)).map(variants);
  return { raw: String(q || ''), tokens };
}

const has = (hay: Form, v: Form) => hay.b.includes(v.b) || (!!v.l && hay.l.includes(v.l));

// 当たったか。当たったら { by: 当たった関連ワード(タイトルだけで当たったら '') }、外れたら null
export function matchItem(item: SearchItem, q: ParsedQuery): { by: string } | null {
  if (!q.tokens.length) return null;
  const title = form(item.title);
  const kws = item.keywords.map((w) => ({ raw: w, f: form(w) }));
  // 1語のときは、前の検索で当たるものも当たり
  const k = q.tokens.length === 1 ? oldNorm(q.raw) : '';
  if (k) {
    if (oldNorm(item.title).includes(k)) return { by: '' };
    const kw = item.keywords.find((w) => oldNorm(w).includes(k) || k.includes(oldNorm(w)));
    if (kw) return { by: kw };
  }
  let by = '';
  for (const vs of q.tokens) {
    const inTitle = vs.some((v) => has(title, v));
    const kw = kws.find((w) => vs.some((v) => has(w.f, v) || (!!w.f.b && v.b.includes(w.f.b))));
    if (!inTitle && !kw) return null;
    if (!inTitle && kw && !by) by = kw.raw;
  }
  return { by };
}
