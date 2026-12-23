// Les schémas du site portent leur police.
// Une page montre un schéma dans une balise <img> : le navigateur n'y charge aucun fichier de police, et les
// libellés tombent dans sa police de secours. Le build ajoute donc à la copie servie de chaque SVG les polices
// de la charte (assets/fonts/static, licence OFL), réduites aux seuls caractères que ce schéma écrit.
// Les SVG de definitions/ ne changent pas.
import fs from 'node:fs';
import path from 'node:path';
import subsetFont from 'subset-font';

// Les mêmes graisses que les PNG de référence : le 700 d'Archivo se compose avec le 600.
const FACES = [
  { famille: 'Archivo Schema', graisse: 400, style: 'normal', fichier: 'ArchivoSchema-Regular.ttf' },
  { famille: 'Archivo Schema', graisse: 600, style: 'normal', fichier: 'ArchivoSchema-Bold.ttf' },
  { famille: 'Archivo Schema', graisse: 400, style: 'italic', fichier: 'ArchivoSchema-Italic.ttf' },
  { famille: 'Atkinson Hyperlegible Mono', graisse: 400, style: 'normal', fichier: 'AtkinsonHyperlegibleMono-Regular.ttf' },
  { famille: 'Atkinson Hyperlegible Mono', graisse: 700, style: 'normal', fichier: 'AtkinsonHyperlegibleMono-Bold.ttf' },
];
// Le crénage et les ligatures (« ff ») : sans eux, un libellé n'aurait plus la largeur du PNG de référence.
const REDUCTION = { targetFormat: 'woff2', noHinting: true, keepFeatures: ['kern', 'liga'], dropTables: ['gasp', 'STAT', 'GDEF'] };
// Sans cette règle, un navigateur qui ne place pas les lettres au sous-pixel (fréquent sous Windows et Linux)
// arrondit la chasse de chacune au pixel entier : affiché à 600 px, un libellé s'étire et sort de son cadre.
const CHASSES_EXACTES = 'text{text-rendering:geometricPrecision}';
const PROPS = ['font-family', 'font-weight', 'font-style'];

// Déclarations de police d'un bloc CSS ou d'un attribut style. Le raccourci « font » n'est pas lu : il est refusé.
function declarations(css, ou) {
  const res = [];
  for (const d of css.split(';')) {
    const i = d.indexOf(':');
    if (i < 0) continue;
    const prop = d.slice(0, i).trim().toLowerCase();
    if (prop === 'font') throw new Error(`${ou} : le raccourci « font » n'est pas lu, écrire font-family, font-weight et font-style`);
    if (!PROPS.includes(prop)) continue;
    const important = /!\s*important\s*$/.test(d);
    res.push({ prop, valeur: d.slice(i + 1).replace(/!\s*important\s*$/, '').trim(), important });
  }
  return res;
}

// Règles de police d'une feuille : sélecteurs simples (balise, .classe, balise.classe) et descendants.
function regles(css, ou) {
  const res = [];
  for (const [, selecteurs, corps] of css.replace(/\/\*[\s\S]*?\*\//g, '').matchAll(/([^{}]+)\{([^{}]*)\}/g)) {
    const decls = declarations(corps, ou);
    if (!decls.length) continue;
    for (const s of selecteurs.split(',').map((x) => x.trim())) {
      const parts = s.split(/\s+/).map((p) => p.match(/^([a-z]+)?((?:\.[\w-]+)*)$/i));
      if (parts.some((p) => !p)) throw new Error(`${ou} : sélecteur « ${s} » non lu, la police du schéma ne peut pas être choisie`);
      const chaine = parts.map((p) => ({ balise: p[1], classes: p[2].split('.').filter(Boolean) }));
      const poids = chaine.reduce((n, p) => n + p.classes.length * 100 + (p.balise ? 1 : 0), 0);
      res.push({ chaine, poids, decls });
    }
  }
  return res;
}

const colle = (el, p) => (!p.balise || p.balise === el.balise) && p.classes.every((c) => el.classes.has(c));
function vise(chaine, pile) {
  let i = chaine.length - 1;
  if (!colle(pile.at(-1), chaine[i])) return false;
  i--;
  for (let j = pile.length - 2; j >= 0 && i >= 0; j--) if (colle(pile[j], chaine[i])) i--;
  return i < 0;
}

const ENTITES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
const decode = (t) => t.replace(/&(?:#x([\da-f]+)|#(\d+)|(\w+));/gi, (m, h, d, n) => (h ? String.fromCodePoint(parseInt(h, 16)) : d ? String.fromCodePoint(Number(d)) : ENTITES[n] ?? m));

// Caractères écrits par chaque police : la cascade CSS du schéma, suivie balise par balise.
export function caracteres(svg, ou = 'schéma') {
  const feuille = regles([...svg.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/g)].map((m) => decode(m[1])).join('\n'), ou);
  const usages = new Map();
  const pile = [];
  const corps = svg.replace(/<style[^>]*>[\s\S]*?<\/style>|<!--[\s\S]*?-->|<\?[\s\S]*?\?>/g, '');
  for (const m of corps.matchAll(/<(\/?)([\w:-]+)((?:\s+[\w:-]+\s*=\s*(?:"[^"]*"|'[^']*'))*)\s*(\/?)>|[^<]+/g)) {
    if (m[2] && m[1]) { pile.pop(); continue; }
    if (m[2]) {
      const attrs = Object.fromEntries([...m[3].matchAll(/([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')/g)].map((a) => [a[1], decode(a[2] ?? a[3])]));
      const el = { balise: m[2], classes: new Set((attrs.class || '').split(/\s+/).filter(Boolean)) };
      pile.push(el);
      // Du plus faible au plus fort : attribut de présentation, règle, style en ligne ; « !important » passe devant.
      const candidats = PROPS.filter((p) => attrs[p]).map((prop) => ({ prop, valeur: attrs[prop], rang: -1 }));
      for (const r of feuille) if (vise(r.chaine, pile)) for (const d of r.decls) candidats.push({ ...d, rang: r.poids + (d.important ? 1e6 : 0) });
      for (const d of declarations(attrs.style || '', ou)) candidats.push({ ...d, rang: 1e5 + (d.important ? 1e6 : 0) });
      el.police = { ...pile.at(-2)?.police };
      for (const c of candidats.sort((a, b) => a.rang - b.rang)) el.police[c.prop] = c.valeur;
      if (m[4]) pile.pop();
      continue;
    }
    const el = pile.at(-1);
    if (!el || !pile.some((e) => e.balise === 'text')) continue;
    // Les espaces insécables (U+00A0, U+202F) sont des caractères de la police : seuls les blancs du code se replient.
    const texte = decode(m[0].replace(/[ \t\r\n]+/g, ' '));
    if (!texte.trim()) continue;
    const famille = (el.police['font-family'] || '').split(',')[0].replace(/["']/g, '').trim();
    const graisse = { normal: 400, bold: 700 }[el.police['font-weight']] ?? Number(el.police['font-weight'] || 400);
    const italique = /italic|oblique/.test(el.police['font-style'] || '');
    // La face la plus proche, comme le navigateur : le style d'abord, puis la graisse.
    const faces = FACES.filter((f) => f.famille === famille);
    if (!faces.length) throw new Error(`${ou} : police « ${famille || 'non précisée'} » hors de la charte`);
    const style = faces.filter((f) => (f.style === 'italic') === italique);
    const face = (style.length ? style : faces).reduce((a, b) => (Math.abs(b.graisse - graisse) < Math.abs(a.graisse - graisse) ? b : a));
    if (!usages.has(face)) usages.set(face, new Set());
    for (const c of texte) usages.get(face).add(c);
  }
  return usages;
}

// Copie d'un SVG avec ses polices, et rend le poids ajouté en octets. Un SVG sans texte (un logo) est copié tel quel.
export function createPoseur(repoRoot) {
  const sources = new Map();
  const faits = new Map();
  const source = (f) => {
    if (!sources.has(f)) sources.set(f, fs.readFileSync(path.join(repoRoot, 'assets', 'fonts', 'static', f)));
    return sources.get(f);
  };
  return async function poser(src, dest) {
    const svg = fs.readFileSync(src, 'utf8');
    const usages = caracteres(svg, path.relative(repoRoot, src));
    if (!usages.size) { fs.copyFileSync(src, dest); return 0; }
    const blocs = [];
    for (const face of FACES.filter((f) => usages.has(f))) {
      const texte = [...usages.get(face)].sort().join('');
      const cle = `${face.fichier}|${texte}`;
      if (!faits.has(cle)) {
        const woff2 = await subsetFont(source(face.fichier), texte, REDUCTION);
        faits.set(cle, woff2.toString('base64'));
      }
      blocs.push(`@font-face{font-family:"${face.famille}";font-weight:${face.graisse};font-style:${face.style};src:url(data:font/woff2;base64,${faits.get(cle)}) format("woff2")}`);
    }
    const style = `<style>${blocs.join('')}${CHASSES_EXACTES}</style>`;
    fs.writeFileSync(dest, svg.replace(/<svg[^>]*>/, (m) => m + style));
    return style.length;
  };
}
