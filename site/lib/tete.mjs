// Tête d'une page de définition : la version courte (courte.md) d'abord, puis le texte long, sans dire deux fois
// la même chose. Tout se joue à l'affichage : les fichiers des définitions ne changent pas, et la règle se
// recalcule à chaque construction.
//
//   tete(def) → { courte, corps } en Markdown.
//   - courte : le texte de tête, ou null quand il n'y en a pas, ou quand le texte long le remplace ;
//   - corps : le texte long, sans ses phrases d'ouverture quand la version courte en contient déjà tous les mots.
import { stripMarkdown } from './content.mjs';

// Un texte long à peine plus long que la version courte, et qui n'ajoute presque rien : il se lit seul, en grand.
const LONGUEUR_PROCHE = 1.7;
const MOTS_NEUFS = 8;

const plat = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
// Les mots qui portent le sens : plus de trois lettres ou un chiffre, comparés par leurs six premières lettres
// (« dérivée » et « dérivation »). Une négation compte aussi : une phrase qui dit le contraire n'est pas une redite.
const NEGATIONS = new Set(['pas', 'non', 'sans', 'sauf', 'not', 'no']);
const mots = (s) => plat(s).split(' ').filter((m) => m.length > 3 || /\d/.test(m) || NEGATIONS.has(m)).map((m) => m.slice(0, 6));
// Fin de phrase suivie d'une majuscule ; une initiale (« W. Dai ») ou une abréviation ne finit pas une phrase.
const PHRASES = /(?<!(?:^|[\s(«])[A-Z]\.)(?<!\b(?:Inc|etc|cf|ex|env|vs|e\.g|i\.e)\.)(?<=[.!?])\s+(?=[*"«(]*[A-ZÀ-Ý])/;
// Liste, code, formule ou tableau : le texte long montre autre chose que des phrases.
const COMPOSE = /^\s*([-*]|\d+\.)\s|```|\$\$|^\|/m;

export function tete(def) {
  const corps = def.body;
  if (!def.courteMd || !def.courte) return { courte: null, corps };
  const dits = new Set(mots(def.courte));
  const neufs = (s) => mots(s).filter((m) => !dits.has(m)).length;

  const long = stripMarkdown(corps);
  const simple = !def.assets.length && !COMPOSE.test(corps);
  if (simple && long.length <= def.courte.length * LONGUEUR_PROCHE && neufs(long) <= MOTS_NEUFS) return { courte: null, corps };

  const [premier, ...suite] = corps.trim().split(/\n\s*\n/);
  const phrases = premier.split(PHRASES);
  let k = 0;
  while (k < phrases.length && !neufs(stripMarkdown(phrases[k]))) k++;
  if (!k) return { courte: def.courteMd, corps };
  const reste = [phrases.slice(k).join(' '), ...suite].filter(Boolean).join('\n\n');
  // Rien de plus que la version courte : le texte long se lit seul.
  return reste ? { courte: def.courteMd, corps: reste } : { courte: null, corps };
}
