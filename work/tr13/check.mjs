// node tr13/check.mjs <lang> <ui.1|ui.2|cl> — vérifie tr13/out/<lang>.<part>.txt
import { readFileSync, existsSync } from 'node:fs';
const [lang, part] = process.argv.slice(2);
const W = '/home/claude/hs-work/tr13';
const SCRIPT = { ar: /[؀-ۿ]/, ja: /[぀-ヿ一-鿿]/, ko: /[가-힯]/, zh: /[一-鿿]/, 'zh-TW': /[一-鿿]/, hi: /[ऀ-ॿ]/, ru: /[Ѐ-ӿ]/, th: /[฀-๿]/ };
const inp = readFileSync(`${W}/in/${part}.txt`, 'utf8').split('\n').filter(Boolean);
const f = `${W}/out/${lang}.${part}.txt`;
if (!existsSync(f)) { console.log('AUCUN FICHIER ' + f); process.exit(1); }
const out = readFileSync(f, 'utf8').split('\n').filter((l) => l.trim());
const errs = [];
const ph = (s) => (s.match(/\{\w+\}/g) || []).sort().join(',');
const tags = (s) => (s.match(/<\/?\w+[^>]*>/g) || []).map((t) => t.replace(/\s.*>/, '>')).sort().join(',');
let native = 0, letters = 0, same = 0;
const key = (l) => part === 'cl' ? l.split('|').slice(0, 2).join('|') : l.split('|')[0];
if (out.length !== inp.length) errs.push(`${out.length} lignes au lieu de ${inp.length}`);
inp.forEach((src, i) => {
  const o = out[i]; if (!o) return;
  const s = src.split('|');
  if (key(o) !== key(src)) { errs.push(`ligne ${i + 1} : attendu « ${key(src)} », trouvé « ${key(o).slice(0, 40)} »`); return; }
  let texts = [], fr = [];
  if (part === 'cl') {
    const p = o.split('|');
    if (s[0] === 'P') { if (p.length !== 4) errs.push(`${s[1]} : ${p.length} champs au lieu de 4 (P|id|A|B)`); texts = p.slice(2); fr = [s[2], s[3]]; }
    if (s[0] === 'R') { if (p.length !== 4) errs.push(`${s[1]} : ${p.length} champs au lieu de 4 (R|id|A|B)`);
      [2, 3].forEach((k) => { const n1 = (s[k] || '').split(';').filter(Boolean).length, n2 = (p[k] || '').split(';').filter(Boolean).length; if (n1 !== n2) errs.push(`${s[1]} : ${n2} réponses au lieu de ${n1} (colonne ${k - 1})`); });
      texts = p.slice(2).filter(Boolean); fr = [s[4] || s[2]]; }
    if (s[0] === 'T') { if (p.length !== 3) errs.push(`T ${s[1]} : ${p.length} champs au lieu de 3`); texts = [p[2]]; fr = [s[1]]; }
  } else {
    const t = o.slice(o.indexOf('|') + 1).trim();
    texts = [t]; fr = [s[1]];
    if (ph(t) !== ph(s[1])) errs.push(`${s[0]} : variables ${ph(t) || 'aucune'} au lieu de ${ph(s[1])}`);
    if (tags(t) !== tags(s[1])) errs.push(`${s[0]} : balises HTML ${tags(t) || 'aucune'} au lieu de ${tags(s[1])}`);
    if (t === s[2] && /[a-z]{4}/i.test(t) && t.split(' ').length > 2) same++;
  }
  texts.forEach((t, k) => {
    if (!t || !t.trim()) errs.push(`${s[1] || s[0]} : traduction vide`);
    const stripped = t.replace(/\{\w+\}|<[^>]+>/g, '');
    if (/\p{L}{3}/u.test(stripped)) { letters++; if (SCRIPT[lang] ? SCRIPT[lang].test(stripped) : true) native++; }
  });
});
if (SCRIPT[lang] && letters && native / letters < 0.9) errs.push(`seulement ${Math.round(100 * native / letters)} % des lignes sont dans l’écriture de la langue`);
if (!SCRIPT[lang] && same > inp.length * 0.08) errs.push(`${same} lignes identiques à l’anglais : pas traduites ?`);
if (errs.length) { console.log(`${lang}.${part} : ${errs.length} erreur(s)`); errs.slice(0, 40).forEach((e) => console.log('  ✗ ' + e)); process.exit(1); }
console.log(`${lang}.${part} : OK — ${out.length} lignes`);
