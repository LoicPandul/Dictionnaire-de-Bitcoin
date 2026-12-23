// Fichiers de configuration de Cloudflare Pages, écrits dans dist/ au build :
// _headers (cache et sécurité) et _redirects (anciennes formes d'adresse).
// Doc : https://developers.cloudflare.com/pages/configuration/headers/ et /redirects/

// inlineHash : empreinte SHA-256 du seul script en ligne (thème et classe js), autorisé par la CSP.
export function headers({ inlineHash }) {
  const csp = [
    "default-src 'self'",
    `script-src 'self' 'sha256-${inlineHash}'`,
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data:",
    "font-src 'self' data:", // data: pour la police que chaque schéma SVG porte (lib/schemas.mjs), quand il s'ouvre seul
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
  ].join('; ');
  return `/*
  Content-Security-Policy: ${csp}
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()
  X-Frame-Options: DENY

# Fichiers à empreinte ou qui ne changent pas de nom sans changer de contenu : un an.
/css/*
  Cache-Control: public, max-age=31536000, immutable
/js/*
  Cache-Control: public, max-age=31536000, immutable
/fonts/*
  Cache-Control: public, max-age=31536000, immutable
/katex/*
  Cache-Control: public, max-age=31536000, immutable

# Images et données : une semaine, revalidées ensuite.
/img/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=86400
/video/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=86400
/:slug/assets/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=86400
/en/:slug/assets/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=86400
/recherche.json
  Cache-Control: public, max-age=3600, stale-while-revalidate=86400
/tranche.json
  Cache-Control: public, max-age=3600, stale-while-revalidate=86400
/en/recherche.json
  Cache-Control: public, max-age=3600, stale-while-revalidate=86400
/en/tranche.json
  Cache-Control: public, max-age=3600, stale-while-revalidate=86400

/dictionnaire-de-bitcoin.pdf
  Content-Disposition: inline; filename="dictionnaire-de-bitcoin.pdf"
  Cache-Control: public, max-age=86400
`;
}

// L'ancien préfixe de pandul.fr mène aux bonnes adresses ; les catégories renommées en 2027
// (anciennes → nouvelles, calculées par le build) mènent à leur remplaçante.
// traductions : [slug français, slug anglais] des entrées traduites ; /en/<slug français>/ mène à la page anglaise.
// retirees : [ancienne adresse, page qui la remplace] des entrées sorties du dictionnaire.
export function redirects({ anciennes = [], traductions = [], retirees = [] } = {}) {
  return [
    ...(retirees.length ? ['# Entrées retirées du dictionnaire ou renommées', ...retirees.map(([a, b]) => `${a} ${b} 301`), ''] : []),
    ...(traductions.length ? ['# Une entrée traduite, demandée sous /en/ avec son slug français', ...traductions.map(([fr, en]) => `/en/${fr}/ /en/${en}/ 301`), ''] : []),
    ...(anciennes.length ? ['# Catégories renommées par l’édition 2027', ...anciennes.flatMap(([a, b]) => [`/categorie/${a}/ /categorie/${b}/ 301`, `/dictionnaire/categorie/${a}/ /categorie/${b}/ 301`]), ''] : []),
    '# Ancien préfixe de pandul.fr, si quelqu’un recopie une adresse à la main',
    '/dictionnaire/ / 301',
    '/dictionnaire/categorie/:cat/ /categorie/:cat/ 301',
    '/dictionnaire/lettre/:l/ /lettre/:l/ 301',
    '/dictionnaire/:slug/ /:slug/ 301',
    '',
  ].join('\n');
}
