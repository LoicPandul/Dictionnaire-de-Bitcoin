// Vérifie le site construit (site/dist) :
//   - une page par définition de definitions/fr, en français et sous /en/ (slug anglais si traduite) ;
//   - aucun lien interne cassé (fichier ou ancre) dans toutes les pages ;
//   - le contrat d'URL attendu par les redirections de pandul.fr :
//       /<slug>/, /categorie/<slug>/, /lettre/<lettre>/ ;
//   - si le dépôt pandul.fr est présent, mêmes slugs que ses collections Jekyll.
//
//   node check.mjs [--pandul ~/Documents/GitHub/pandul.fr] [--base http://hôte:port]
// Avec --base, chaque adresse vérifiée est aussi demandée au serveur (code 200 attendu).
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { url } from './config.mjs';
import { loadDictionary } from './lib/content.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const dist = path.join(here, 'dist');
const arg = (name, fallback) => {
  const i = process.argv.indexOf(name);
  return i > -1 ? process.argv[i + 1] : fallback;
};
const pandulDir = arg('--pandul', path.join(os.homedir(), 'Documents/GitHub/pandul.fr')).replace(/^~/, os.homedir());
const base = arg('--base', null);

let failures = 0;
const ok = (msg) => console.log(`  ok   ${msg}`);
const ko = (msg) => {
  failures++;
  console.log(`  ÉCHEC ${msg}`);
};

if (!fs.existsSync(path.join(dist, 'index.html'))) {
  console.error('dist/ est vide : lancez d’abord « node build.mjs ».');
  process.exit(1);
}

// 1. Une page par définition
const sourceDir = path.join(here, '..', 'definitions', 'fr');
const sourceSlugs = [];
for (const letter of fs.readdirSync(sourceDir).filter((d) => /^[a-z]$/.test(d))) {
  for (const entry of fs.readdirSync(path.join(sourceDir, letter))) {
    const meta = path.join(sourceDir, letter, entry, 'metadata.yaml');
    if (fs.existsSync(meta)) sourceSlugs.push(fs.readFileSync(meta, 'utf8').match(/^slug:\s*"?([^"\n]+)"?/m)[1]);
  }
}
const built = sourceSlugs.filter((s) => fs.existsSync(path.join(dist, s, 'index.html')));
console.log('Pages de définition');
(built.length === sourceSlugs.length ? ok : ko)(`${built.length} pages pour ${sourceSlugs.length} définitions dans definitions/fr`);

// 2. Comparaison avec pandul.fr
const samples = { definitions: [], categories: [], letters: [] };
if (fs.existsSync(path.join(pandulDir, '_dictionnaire'))) {
  console.log(`Comparaison avec ${pandulDir}`);
  const pandulSlugs = fs.readdirSync(path.join(pandulDir, '_dictionnaire')).filter((f) => f.endsWith('.md')).map((f) => f.replace(/\.md$/, '')).sort();
  (built.length >= pandulSlugs.length ? ok : ko)(`${pandulSlugs.length} définitions sur pandul.fr, ${built.length} ici`);
  const redirs = fs.readFileSync(path.join(dist, '_redirects'), 'utf8');
  // Une entrée retirée en 2027 compte si _redirects la mène à une page qui existe.
  const absents = pandulSlugs.filter((s) => !fs.existsSync(path.join(dist, s, 'index.html')));
  const rediriges = absents.filter((s) => {
    const vers = redirs.match(new RegExp(`^/${s}/ (/[a-z0-9/-]+/) 301$`, 'm'))?.[1];
    return vers && fs.existsSync(path.join(dist, vers, 'index.html'));
  });
  const missing = absents.filter((s) => !rediriges.includes(s));
  (missing.length === 0 ? ok : ko)(`slugs de pandul.fr absents ici : ${missing.length}${missing.length ? ` (${missing.slice(0, 5).join(', ')}…)` : ''}, redirigés : ${rediriges.length}${rediriges.length ? ` (${rediriges.join(', ')})` : ''}`);
  const presents = pandulSlugs.filter((s) => !absents.includes(s));
  const step = Math.floor(presents.length / 10);
  samples.definitions = Array.from({ length: 10 }, (_, i) => presents[i * step + 3]);
  const cats = fs.readdirSync(path.join(pandulDir, '_categorie')).map((f) => f.replace(/\.md$/, ''));
  // Une catégorie renommée en 2027 compte si _redirects la mène à sa remplaçante.
  const catMissing = cats.filter((c) => !fs.existsSync(path.join(dist, 'categorie', c, 'index.html')));
  const catRedirigees = catMissing.filter((c) => new RegExp(`^/categorie/${c}/ /categorie/[a-z0-9-]+/ 301$`, 'm').test(redirs));
  (catMissing.length === catRedirigees.length ? ok : ko)(`${cats.length} catégories de pandul.fr : ${cats.length - catMissing.length} présentes, ${catRedirigees.length} redirigées (${catRedirigees.join(', ') || 'aucune'}), ${catMissing.length - catRedirigees.length} perdues`);
  const lets = fs.readdirSync(path.join(pandulDir, '_lettre')).map((f) => f.replace(/\.md$/, ''));
  const letMissing = lets.filter((l) => !fs.existsSync(path.join(dist, 'lettre', l, 'index.html')));
  (letMissing.length === 0 ? ok : ko)(`${lets.length} lettres de pandul.fr, absentes ici : ${letMissing.length}`);
  samples.categories = [cats.sort()[0], 'lightning-network'];
  samples.letters = ['a', 'q'];
} else {
  console.log(`(pandul.fr introuvable dans ${pandulDir} : comparaison sautée)`);
  samples.definitions = sourceSlugs.slice(0, 10);
  samples.categories = ['bip'];
  samples.letters = ['a'];
}

// 3. Contrat d'URL sur un échantillon : fichier présent et adresse canonique exacte
console.log('Contrat d’URL (échantillon)');
const paths = [
  '/',
  ...samples.definitions.map((s) => `/${s}/`),
  ...samples.categories.map((c) => `/categorie/${c}/`),
  ...samples.letters.map((l) => `/lettre/${l}/`),
];
for (const p of paths) {
  const file = path.join(dist, p, 'index.html');
  if (!fs.existsSync(file)) {
    ko(`${p} : fichier absent`);
    continue;
  }
  const canonical = fs.readFileSync(file, 'utf8').match(/<link rel="canonical" href="([^"]+)">/)?.[1];
  if (canonical !== `${url}${p}`) {
    ko(`${p} : canonique ${canonical}`);
    continue;
  }
  if (base) {
    const res = await fetch(new URL(p, base));
    if (res.status !== 200) {
      ko(`${p} : HTTP ${res.status}`);
      continue;
    }
    ok(`${p} → ${canonical} · HTTP 200`);
  } else ok(`${p} → ${canonical}`);
}

// Entrées retirées : chaque ancienne adresse, dans les deux langues, mène à une page qui existe, en une étape.
const tsvRetirees = path.join(here, '..', 'docs', 'edition-2027', 'entrees-retirees.tsv');
if (fs.existsSync(tsvRetirees)) {
  const regles = new Map(fs.readFileSync(path.join(dist, '_redirects'), 'utf8').split('\n').filter((l) => l.startsWith('/')).map((l) => l.split(' ').slice(0, 2)));
  const adresses = fs.readFileSync(tsvRetirees, 'utf8').split('\n').slice(1).filter(Boolean).flatMap((l) => {
    const [slug, slugEn] = l.split('\t');
    return [`/${slug}/`, `/en/${slug}/`, ...(slugEn ? [`/en/${slugEn}/`] : [])];
  });
  const uniques = [...new Set(adresses)];
  const perdues = uniques.filter((a) => !regles.has(a) || !fs.existsSync(path.join(dist, regles.get(a), 'index.html')));
  (perdues.length === 0 ? ok : ko)(`${uniques.length} adresses d'entrées retirées, toutes redirigées vers une page${perdues.length ? ` ; perdues : ${perdues.slice(0, 5).join(', ')}` : ''}`);
}

// 4. Sitemap et données structurées
const sitemap = fs.readFileSync(path.join(dist, 'sitemap.xml'), 'utf8');
const locs = (sitemap.match(/<loc>/g) || []).length;
const absentsSitemap = sourceSlugs.filter((s) => !sitemap.includes(`<loc>${url}/${s}/</loc>`));
(absentsSitemap.length === 0 ? ok : ko)(`sitemap : ${locs} adresses, toutes les définitions françaises comprises`);
const sample = fs.readFileSync(path.join(dist, samples.definitions[0], 'index.html'), 'utf8');
(/"@type":"DefinedTerm"/.test(sample) && /"inDefinedTermSet"/.test(sample) ? ok : ko)('JSON-LD DefinedTerm sur les définitions');
(/"@type":"DefinedTermSet"/.test(fs.readFileSync(path.join(dist, 'index.html'), 'utf8')) ? ok : ko)('JSON-LD DefinedTermSet sur l’accueil');
(fs.existsSync(path.join(dist, 'dictionnaire-de-bitcoin.pdf')) ? ok : ko)('PDF téléchargeable');

// 5. Anglais, chronologie, spécifications
console.log('Édition 2027 et anglais');
// Les pages anglaises attendues viennent du même chargeur que le build : slug anglais pour une
// entrée traduite, slug français pour une entrée encore en français, aucune page pour une exclue.
const en = loadDictionary(path.join(here, '..'), { lang: 'en' }).definitions;
const page = (l, slug) => path.join(dist, l, slug, 'index.html');
const enManquantes = en.filter((d) => !fs.existsSync(page('en', d.slug)));
(enManquantes.length === 0 ? ok : ko)(`${en.length - enManquantes.length} pages sous /en/ pour ${en.length} définitions${enManquantes.length ? ` ; manquantes : ${enManquantes.slice(0, 5).map((d) => d.slug).join(', ')}` : ''}`);
const traduites = en.filter((d) => d.lang === 'en');
const lire = (f) => (fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : '');
const malTraduites = traduites.filter((d) => {
  const html = lire(page('en', d.slug));
  return !/<html lang="en"/.test(html) || /class="avis-langue"/.test(html) || /<div class="prose" lang=/.test(html) || !html.includes(`<link rel="canonical" href="${url}/en/${d.slug}/">`) || !html.includes(`hreflang="fr" href="${url}/${d.slugs.fr}/"`);
});
(malTraduites.length === 0 ? ok : ko)(`${traduites.length} définitions traduites : texte anglais, sans mention de repli, canonique propre, lien vers la page française${malTraduites.length ? ` ; en défaut : ${malTraduites.slice(0, 5).map((d) => d.slug).join(', ')}` : ''}`);
const replis = en.filter((d) => d.lang !== 'en');
const replisMuets = replis.filter((d) => !/class="avis-langue"/.test(lire(page('en', d.slug))));
(replisMuets.length === 0 ? ok : ko)(`${replis.length} définitions encore en français sous /en/, chacune avec sa mention${replisMuets.length ? ` ; sans mention : ${replisMuets.slice(0, 5).map((d) => d.slug).join(', ')}` : ''}`);
const absentesSitemapEn = traduites.filter((d) => !sitemap.includes(`<loc>${url}/en/${d.slug}/</loc>`));
(absentesSitemapEn.length === 0 ? ok : ko)(`sitemap : les ${traduites.length} définitions anglaises y sont`);
// Schémas : chaque image a un texte alternatif, et une traduction montre autant d'images que le français.
const figures = (html) => [...html.matchAll(/<figure class="figure[^"]*"><div class="figure-cadre"[^>]*><a [^>]*><img src="([^"]+)" alt="([^"]*)"/g)].map((m) => ({ src: m[1], alt: m[2] }));
let nImg = 0;
const sansAlt = [];
const moinsDImages = [];
for (const d of en) {
  const fr = figures(lire(page('', d.slugs.fr)));
  const enF = figures(lire(page('en', d.slug)));
  nImg += fr.length + enF.length;
  for (const [l, f] of [['', fr], ['en', enF]]) if (f.some((x) => !x.alt.trim())) sansAlt.push(`${l || 'fr'}/${d.slug}`);
  if (d.lang === 'en' && enF.length < fr.length) moinsDImages.push(d.slug);
}
(sansAlt.length === 0 ? ok : ko)(`${nImg} images dans les définitions, toutes avec un texte alternatif${sansAlt.length ? ` ; sans : ${sansAlt.slice(0, 5).join(', ')}` : ''}`);
// Police des schémas : une page ne peut pas la charger pour une image, chaque SVG qui écrit du texte porte la sienne.
const svgsServis = [...new Set(en.flatMap((d) => [...figures(lire(page('', d.slugs.fr))), ...figures(lire(page('en', d.slug)))].map((x) => x.src)))].filter((s) => s.endsWith('.svg'));
const avecTexte = svgsServis.filter((s) => /<text[\s>]/.test(lire(path.join(dist, s))));
const sansPolice = avecTexte.filter((s) => { const x = lire(path.join(dist, s)); return !/@font-face\{[^}]*src:url\(data:font\/woff2;base64,/.test(x) || /url\((?!["']?(?:#|data:))|@import/.test(x); });
(sansPolice.length === 0 ? ok : ko)(`${avecTexte.length} schémas SVG avec du texte, chacun avec sa police et sans fichier extérieur${sansPolice.length ? ` ; en défaut : ${sansPolice.slice(0, 5).join(', ')}` : ''}`);
(moinsDImages.length === 0 ? ok : ko)(`chaque traduction montre les schémas de la page française${moinsDImages.length ? ` ; en manque : ${moinsDImages.slice(0, 8).join(', ')}` : ''}`);
for (const p of ['/en/', '/chronologie/', '/en/timeline/', '/specifications/', '/en/specifications/', '/partie/personnes/', '/en/part/people/', '/en/404.html']) {
  const f = p.endsWith('.html') ? path.join(dist, p) : path.join(dist, p, 'index.html');
  (fs.existsSync(f) ? ok : ko)(`${p}`);
}
const chronoEn = lire(path.join(dist, 'en', 'timeline', 'index.html'));
const chronoFr = lire(path.join(dist, 'chronologie', 'index.html'));
const nb = (html, re) => (html.match(re) || []).length;
const dates = nb(chronoFr, /<li class="evt" /g);
(dates > 0 && nb(chronoEn, /<li class="evt" /g) === dates && !/<div class="evt-corps" lang=|class="avis-langue"/.test(chronoEn) && nb(chronoEn, /class="evt-sources"/g) === nb(chronoFr, /class="evt-sources"/g) ? ok : ko)(`chronologie anglaise : ${dates} dates en anglais, avec les sources des dates françaises`);
const enHome = fs.readFileSync(path.join(dist, 'en', 'index.html'), 'utf8');
(/<html lang="en"/.test(enHome) && /hreflang="fr"/.test(enHome) ? ok : ko)('accueil anglais : lang="en" et liens hreflang');

// Crédits des images de tiers (assets[].credit et credit_en dans metadata.yaml) : affichés sous l'image, chacun dans sa langue.
const esc = (x) => x.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const credits = [];
for (const letter of fs.readdirSync(sourceDir).filter((d) => /^[a-z]$/.test(d))) {
  for (const entry of fs.readdirSync(path.join(sourceDir, letter))) {
    const meta = path.join(sourceDir, letter, entry, 'metadata.yaml');
    if (!fs.existsSync(meta)) continue;
    const txt = fs.readFileSync(meta, 'utf8');
    const slug = txt.match(/^slug:\s*"?([^"\n]+)"?/m)[1];
    const lus = (champ) => [...txt.matchAll(new RegExp(`^\\s{4}${champ}:\\s*"(.*)"\\s*$`, 'gm'))].map((m) => m[1].replace(/\\"/g, '"'));
    const enAnglais = lus('credit_en');
    lus('credit').forEach((c, i) => credits.push([slug, { fr: c, en: enAnglais[i] }]));
  }
}
// Le site compose les apostrophes typographiques (’) : on compare apostrophes confondues.
const apos = (x) => x.replace(/['’]/g, '’');
// Une définition encore en français sous /en/ garde le crédit français, comme son texte.
const enParSlug = new Map(en.map((d) => [d.slugs.fr, d]));
const sansCredit = credits.filter(([slug, c]) => [['', slug, 'fr'], ['en', enParSlug.get(slug)?.slug, enParSlug.get(slug)?.lang]].filter(([, s]) => s).some(([l, s, langue]) => {
  // Les espaces fines insécables posées au build (« B », 1 000) comptent comme des espaces.
  const html = apos(lire(page(l, s))).replace(/\u202f/g, ' ');
  return !c[langue] || !html.includes(apos(`class="figure-credit">`)) || !html.includes(apos(`<span lang="${langue}">${esc(c[langue])}</span>`));
}));
(sansCredit.length === 0 ? ok : ko)(`${credits.length} image(s) créditée(s), crédit affiché sous l'image en français et en anglais${sansCredit.length ? ` ; manquant : ${sansCredit.map(([s]) => s).join(', ')}` : ''}`);

// Version courte en tête : chaque entrée qui en a une la montre avant le texte long, ou montre un texte qui se lit seul.
// Et les BIP numérotés, à leur page et plus à la lettre B : lettres et BIP font ensemble tout le dictionnaire.
for (const [l, dico] of [['', loadDictionary(path.join(here, '..'), { lang: 'fr' })], ['en', loadDictionary(path.join(here, '..'), { lang: 'en' })]]) {
  const nom = l || 'fr';
  const avecCourte = dico.definitions.filter((d) => d.courte);
  let seuls = 0;
  const muettes = avecCourte.filter((d) => {
    const html = lire(page(l, d.slug));
    if (/<div class="chapo"[^>]*>\s*<p>[\s\S]*?<\/div>\s*<h2 class="prose-titre">[^<]+<\/h2>\s*<div class="prose"[^>]*>\s*</.test(html)) return false;
    if (/class="mot[^"]* mot--bref/.test(html)) { seuls++; return false; }
    return true;
  });
  (muettes.length === 0 ? ok : ko)(`version courte en tête (${nom}) : ${avecCourte.length - seuls} pages, plus ${seuls} dont le texte se lit seul${muettes.length ? ` ; sans tête : ${muettes.slice(0, 5).map((d) => d.slug).join(', ')}` : ''}`);
  const enLettres = [...dico.letters.values()].reduce((n, x) => n + x.length, 0);
  const pageB = lire(page(l ? 'en/letter' : 'lettre', 'b'));
  const nBip = dico.bips.length;
  const dansB = dico.bips.filter((d) => new RegExp(`class="entree" href="${l ? '/en' : ''}/${d.slug}/"`).test(pageB)).length;
  const pageBip = lire(page(l ? 'en/category' : 'categorie', 'bip'));
  const auxBip = dico.bips.filter((d) => pageBip.includes(`class="entree" href="${l ? '/en' : ''}/${d.slug}/"`)).length;
  (enLettres + nBip === dico.definitions.length && !dansB && auxBip === nBip && pageB.includes('class="lettre-bip"') ? ok : ko)(`${enLettres} mots dans les lettres et ${nBip} BIP à leur page (${nom}), soit ${enLettres + nBip} pour ${dico.definitions.length} définitions ; ${dansB} BIP listé(s) à la lettre B`);
}

// 6. Liens internes : chaque href ou src qui commence par « / » mène à un fichier, et son ancre existe.
console.log('Liens internes');
const pages = [];
const walk = (dir) => { for (const e of fs.readdirSync(dir, { withFileTypes: true })) { const f = path.join(dir, e.name); if (e.isDirectory()) walk(f); else if (e.name.endsWith('.html')) pages.push(f); } };
walk(dist);
const idsCache = new Map();
const idsDe = (file) => {
  if (!idsCache.has(file)) idsCache.set(file, new Set([...fs.readFileSync(file, 'utf8').matchAll(/\sid="([^"]+)"/g)].map((m) => m[1])));
  return idsCache.get(file);
};
const cible = (p) => {
  const f = path.join(dist, decodeURIComponent(p));
  if (p.endsWith('/')) return fs.existsSync(path.join(f, 'index.html')) ? path.join(f, 'index.html') : null;
  return fs.existsSync(f) && fs.statSync(f).isFile() ? f : null;
};
const casses = new Map();
let nLiens = 0;
for (const page of pages) {
  const html = fs.readFileSync(page, 'utf8');
  for (const m of html.matchAll(/\s(?:href|src)="([^"]+)"/g)) {
    const v = m[1].replace(/&amp;/g, '&');
    if (v.startsWith('//') || !(v.startsWith('/') || v.startsWith('#'))) continue;
    nLiens++;
    const [chemin, ancre] = v.split('#');
    const fichier = chemin ? cible(chemin.split('?')[0]) : page;
    let erreur = null;
    if (!fichier) erreur = 'cible absente';
    else if (ancre && /\.(html|svg)$/.test(fichier) && !idsDe(fichier).has(decodeURIComponent(ancre))) erreur = 'ancre absente';
    if (erreur) {
      const k = `${v} (${erreur})`;
      if (!casses.has(k)) casses.set(k, path.relative(dist, page));
    }
  }
}
(casses.size === 0 ? ok : ko)(`${nLiens} liens internes dans ${pages.length} pages, ${casses.size} cassé(s)`);
for (const [k, p] of [...casses].slice(0, 15)) console.log(`       ${k} dans ${p}`);

// 7. Coupe des résumés : la règle des mots-outils et celle des références sont recopiées dans les scripts du navigateur.
console.log('Règles recopiées');
const sources = ['lib/templates.mjs', 'static/js/site.js', 'static/js/accueil.js'].map((f) => [f, fs.readFileSync(path.join(here, f), 'utf8')]);
for (const [nom, motif] of [['mots-outils', /\/\\s\(\(\?:\[dljnmstc\][^\n]*?\)\$\/i/], ['références insécables', /\/\\b\(\?:\(\?:BIP[^\n]*?\\b\/g/]]) {
  const vus = sources.map(([f, s]) => [f, s.match(motif)?.[0]]);
  const pareils = vus.every(([, m]) => m && m === vus[0][1]);
  (pareils ? ok : ko)(`règle des ${nom} identique dans ${vus.map(([f]) => f).join(', ')}`);
}

for (const [nom, motif] of [['fins de phrase', /const FIN_PHRASE = ([^\n]+)/], ['sigles', /const SIGLE = ([^\n]+)/]]) {
  const vus = sources.map(([f, s]) => [f, s.match(motif)?.[1]]).filter(([f, m]) => m || f !== 'static/js/accueil.js');
  (vus.length > 1 && vus.every(([, m]) => m && m === vus[0][1]) ? ok : ko)(`règle des ${nom} identique dans ${vus.map(([f]) => f).join(', ')}`);
}

// 8. Index de recherche : chaque terme mène à une page, et le fichier des résumés a une ligne par terme, dans le même ordre.
console.log('Index de recherche');
for (const [prefixe, nom] of [['', 'français'], ['en/', 'anglais']]) {
  const index = JSON.parse(fs.readFileSync(path.join(dist, prefixe, 'recherche.json'), 'utf8'));
  const resumes = JSON.parse(fs.readFileSync(path.join(dist, index.resumes), 'utf8'));
  const perdus = index.terms.filter(([, slug]) => !fs.existsSync(path.join(dist, prefixe, slug, 'index.html')));
  (index.terms.length && !perdus.length ? ok : ko)(`${index.terms.length} termes, sans page : ${perdus.length} (${nom})`);
  (resumes.length === index.terms.length ? ok : ko)(`${resumes.length} résumés pour ${index.terms.length} termes (${nom})`);
}

console.log(failures ? `\n${failures} échec(s).` : '\nTout est conforme.');
process.exit(failures ? 1 : 0);
