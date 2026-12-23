// Mesure les textes de tous les schémas SVG servis (site/dist, français et anglais) dans un vrai navigateur :
// un texte qui sort de son cadre, qui le touche, qui sort de l'image ou qui en chevauche un autre est une erreur.
//
//   npm run build && npm run schemas
//   node tools/textes-schemas.mjs [dossier] [--largeurs 559,612,640] [--detail]
//
// Le Chrome sans interface de Playwright est le plus sévère : la chasse de chaque lettre y est arrondie au pixel
// entier (pas de positionnement au sous-pixel), ce qui étire les libellés affichés en petit. Un autre navigateur
// peut ne pas le faire : le contrôle le dit alors. Les largeurs sont celles que
// prend un schéma dans une page (559 à 612 px sur un grand écran, 640 px sur un téléphone), et sa taille réelle.
// Navigateur : CHROME_PATH, le Chrome sans interface de Playwright (celui qui arrondit), ou Chrome et Chromium. Node 22 ou plus récent.
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ici = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const option = (nom, defaut) => { const i = args.indexOf(nom); return i < 0 ? defaut : args.splice(i, 2)[1]; };
const largeurs = option('--largeurs', '559,592,600,612,640,1280').split(',').map(Number);
const detail = args.includes('--detail');
const dist = path.resolve(args.find((a) => !a.startsWith('--')) || path.join(ici, '..', 'dist'));
const ONGLETS = Math.min(6, Math.max(2, os.cpus().length >> 1));

function chrome() {
  const commandes = ['google-chrome-stable', 'google-chrome', 'chromium', 'chromium-browser'].map((c) => {
    try { return execFileSync('which', [c], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim(); } catch { return ''; }
  });
  const pw = path.join(os.homedir(), '.cache', 'ms-playwright');
  const locaux = (re, ...fin) => (fs.existsSync(pw) ? fs.readdirSync(pw).filter((d) => re.test(d))
    .sort((a, b) => b.split('-')[1] - a.split('-')[1]).map((d) => path.join(pw, d, ...fin)) : []);
  return [process.env.CHROME_PATH, ...locaux(/^chromium_headless_shell-\d+$/, 'chrome-headless-shell-linux64', 'chrome-headless-shell'),
    ...commandes, ...locaux(/^chromium-\d+$/, 'chrome-linux64', 'chrome')].find((c) => c && fs.existsSync(c));
}

// Exécuté dans la page : un schéma, une largeur d'affichage ; toutes les mesures sont en unités du schéma.
async function mesurer(source, largeur) {
  const BORD = 4;          // un texte s'arrête au moins à 4 unités du bord de son cadre
  const svg = new DOMParser().parseFromString(source, 'image/svg+xml').documentElement;
  const [, , L, H] = svg.getAttribute('viewBox').split(/[\s,]+/).map(Number);
  svg.setAttribute('width', largeur);      // à sa taille d'affichage avant d'entrer dans la page
  svg.setAttribute('height', (largeur * H) / L);
  document.body.replaceChildren(svg);
  await Promise.all([...document.fonts].map((f) => f.load()));
  await document.fonts.ready;
  const o = svg.getBoundingClientRect();
  const k = L / o.width;
  const boite = (el) => {
    const b = el.getBoundingClientRect();
    return { x0: (b.left - o.left) * k, y0: (b.top - o.top) * k, x1: (b.right - o.left) * k, y1: (b.bottom - o.top) * k };
  };
  const textes = [];
  for (const el of svg.querySelectorAll('text, tspan')) {
    if (el.querySelector('tspan')) continue;
    const t = el.textContent.replace(/\s+/g, ' ').trim();
    if (!t) continue;
    const b = boite(el);
    if (b.x1 - b.x0 < 1) continue;
    const pad = (b.y1 - b.y0) * 0.2;   // la boîte d'un texte est plus haute que son encre
    textes.push({ t, suite: el.tagName === 'tspan' && !el.hasAttribute('x') && el.parentNode, x0: b.x0, x1: b.x1, y0: b.y0 + pad, y1: b.y1 - pad });
  }
  const cadres = [...svg.querySelectorAll('rect')].filter((r) => !r.closest('defs, pattern, marker, clipPath, mask')
    && !r.classList.contains('reserve')).map(boite).filter((c) => c.x1 - c.x0 > 8 && c.y1 - c.y0 > 8);
  const erreurs = [];
  const n = (v) => Math.round(v * 10) / 10;
  textes.forEach((a, i) => {
    if (a.x0 < 0 || a.y0 < 0 || a.x1 > L || a.y1 > H) erreurs.push({ type: 'hors de l\'image', t: a.t, ecart: n(Math.min(a.x0, a.y0, L - a.x1, H - a.y1)) });
    const cx = (a.x0 + a.x1) / 2, cy = (a.y0 + a.y1) / 2;
    // son cadre : le dernier rectangle dessiné sous son milieu (celui du dessus, dans une pile)
    const dans = cadres.filter((c) => cx > c.x0 && cx < c.x1 && cy > c.y0 && cy < c.y1).at(-1);
    if (dans) {
      const e = Math.min(a.x0 - dans.x0, dans.x1 - a.x1);
      if (e < BORD) erreurs.push({ type: e < 0 ? 'sort de son cadre' : 'touche son cadre', t: a.t, ecart: n(e) });
    }
    for (const b of textes.slice(i + 1)) {
      if (b.suite && b.suite === a.suite) continue;     // deux morceaux d'une même ligne, l'un à la suite de l'autre
      const dx = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0), dy = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
      if (dx > 1 && dy > 1) erreurs.push({ type: 'chevauche', t: `${a.t} × ${b.t}`, ecart: -n(dx) });
    }
  });
  return { textes: textes.length, polices: [...document.fonts].filter((f) => f.status !== 'loaded').length, erreurs };
}

const fichiers = fs.readdirSync(dist, { recursive: true }).filter((f) => /(^|\/)assets\/[^/]+\.svg$/.test(f)).sort();
if (!fichiers.length) { console.error(`Aucun schéma dans ${dist} : lancer npm run build.`); process.exit(2); }
const binaire = chrome();
if (!binaire) { console.error('Chrome ou Chromium introuvable : CHROME_PATH=<chemin>.'); process.exit(2); }

const profil = fs.mkdtempSync(path.join(os.tmpdir(), 'schemas-'));
const proc = spawn(binaire, ['--headless', '--no-sandbox', '--disable-gpu', '--remote-debugging-port=0', `--user-data-dir=${profil}`,
  '--force-device-scale-factor=1', '--hide-scrollbars', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const adresse = await new Promise((ok, non) => {
  let journal = '';
  proc.stderr.on('data', (d) => { journal += d; const m = journal.match(/ws:\/\/\S+/); if (m) ok(m[0]); });
  proc.on('exit', () => non(new Error(`le navigateur s'est arrêté : ${journal.slice(-400)}`)));
});
const ws = new WebSocket(adresse);
await new Promise((ok) => ws.addEventListener('open', ok));
let numero = 0;
const attentes = new Map();
ws.addEventListener('message', (m) => {
  const r = JSON.parse(m.data);
  if (!attentes.has(r.id)) return;
  const [ok, non] = attentes.get(r.id);
  attentes.delete(r.id);
  if (r.error) non(new Error(r.error.message)); else ok(r.result);
});
const cdp = (method, params = {}, sessionId) => new Promise((ok, non) => {
  attentes.set(++numero, [ok, non]);
  ws.send(JSON.stringify({ id: numero, method, params, sessionId }));
});

// Le navigateur arrondit-il les chasses ? Un schéma sans la règle geometricPrecision n'y a alors pas la même longueur de texte.
async function arrondit(source, largeur) {
  const svg = new DOMParser().parseFromString(source, 'image/svg+xml').documentElement;
  const [, , L, H] = svg.getAttribute('viewBox').split(/[\s,]+/).map(Number);
  svg.setAttribute('width', largeur);
  svg.setAttribute('height', (largeur * H) / L);
  document.body.replaceChildren(svg);
  await Promise.all([...document.fonts].map((f) => f.load()));
  const longueurs = (rendu) => [...svg.querySelectorAll('text')].map((t) => { t.style.textRendering = rendu; return t.getComputedTextLength(); });
  const exactes = longueurs('geometricPrecision');
  return longueurs('auto').some((l, i) => Math.abs(l - exactes[i]) > 0.5);
}

const resultats = [];
let severe = false;
const file = fichiers.flatMap((f) => largeurs.map((l) => [f, l]));
async function onglet() {
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await cdp('Target.attachToTarget', { targetId, flatten: true });
  for (let t = file.shift(); t; t = file.shift()) {
    const [fichier, largeur] = t;
    const source = fs.readFileSync(path.join(dist, fichier), 'utf8').replace(/<\?[\s\S]*?\?>/g, '');
    severe ||= (await cdp('Runtime.evaluate', { expression: `(${arrondit})(${JSON.stringify(source)}, ${largeur})`, awaitPromise: true, returnByValue: true }, sessionId)).result.value === true;
    const r = await cdp('Runtime.evaluate', { expression: `(${mesurer})(${JSON.stringify(source)}, ${largeur})`, awaitPromise: true, returnByValue: true }, sessionId);
    if (r.exceptionDetails) throw new Error(`${fichier} : ${r.exceptionDetails.exception?.description || r.exceptionDetails.text}`);
    resultats.push({ fichier, largeur, ...r.result.value });
  }
}
try {
  await Promise.all(Array.from({ length: ONGLETS }, onglet));
} finally {
  ws.close();
  proc.kill();
}

const parSchema = new Map();
for (const r of resultats) {
  if (r.polices) r.erreurs.push({ type: 'police non chargée', t: `${r.polices} police(s)`, ecart: 0 });
  for (const e of r.erreurs) {
    const cle = `${r.fichier} | ${e.type.replace(/^(sort de|touche) son cadre$/, 'cadre')} | ${e.t}`;
    const v = parSchema.get(cle);
    if (!v || e.ecart < v.ecart) parSchema.set(cle, { ...e, fichier: r.fichier, largeur: r.largeur });
  }
}
const erreurs = [...parSchema.values()].sort((a, b) => a.fichier.localeCompare(b.fichier));
const vus = resultats.filter((r) => r.largeur === largeurs[0]);
console.log(`${vus.length} schémas, ${vus.reduce((n, r) => n + r.textes, 0)} textes, mesurés à ${largeurs.join(', ')} px de large`);
if (!severe) console.log('  Attention : ce navigateur n\'arrondit pas les chasses, le contrôle est moins sévère (CHROME_PATH=<chrome-headless-shell>).');
for (const e of detail ? erreurs : erreurs.slice(0, 40)) console.log(`  ✗ ${e.fichier} (${e.largeur} px) : « ${e.t} » ${e.type} (${e.ecart})`);
if (!detail && erreurs.length > 40) console.log(`  … et ${erreurs.length - 40} autre(s), avec --detail`);
console.log(erreurs.length ? `${erreurs.length} texte(s) à reprendre dans ${new Set(erreurs.map((e) => e.fichier)).size} schéma(s)` : 'Aucun texte hors de son cadre, aucun chevauchement');
process.exit(erreurs.length ? 1 : 0);
