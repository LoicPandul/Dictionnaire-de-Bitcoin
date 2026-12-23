// Dictionnaire de Bitcoin : scripts communs à toutes les pages.
// Thème, barre, apparitions, transitions entre pages, recherche, suggestions de la 404.
(() => {
  const d = document;
  const root = d.documentElement;
  const reduit = matchMedia('(prefers-reduced-motion: reduce)');
  root.classList.add('anim');
  // Langue de la page : préfixe des adresses (« » ou « /en ») et textes de l'interface (lib/i18n.mjs, js).
  const B = root.dataset.base || '';
  let T = {};
  try { T = JSON.parse(d.getElementById('i18n')?.textContent || '{}'); } catch {}
  const tx = (k, v = {}) => String(T[k] ?? k).replace(/\{(\w+)\}/g, (_, x) => v[x] ?? '');
  // Les catégories d'une partie avaient leur section dans sa page (/partie/technique/#c-protocole) ; elles ont
  // maintenant leur page : une ancienne ancre y mène. Les fragments n'arrivent pas au serveur, d'où ce renvoi ici.
  if (d.body?.classList.contains('p-partie') && location.hash.startsWith('#c-')) {
    const cible = d.getElementById(decodeURIComponent(location.hash.slice(1)))?.querySelector('a[href]');
    if (cible) { location.replace(cible.href); return; }
  }
  const loc = T.locale || 'fr-FR';
  window.dicoTexte = tx;
  const affiche = (t) => String(t).replace(/\b0X([0-9A-F]+)\b/g, '0x$1').replace(/ - /g, '\u00a0– ').replace(/'/g, '’');
  // Résumé coupé au mot (même règle que lib/templates.mjs, resume).
  // Même règle que lib/templates.mjs : jamais de coupe sur un mot-outil, une élision, un nombre ; une initiale n'est pas une fin de phrase.
  const MOTS_OUTILS = /\s((?:[dljnmstc]|qu|lorsqu|puisqu)['’]\S{0,4}|\S{1,3}|\S*\d\S*|que|qui|dont|dans|pour|avec|sans|sous|leur|leurs|cette|entre|plus|moins|très|comme|selon|grâce|afin|parmi|vers|contre|chaque|plusieurs|jusqu['’]à|puis|donc|mais|ainsi|alors|aussi|autre|autres|aucun|aucune|avant|après|auprès|depuis|chez|lors|lorsque|puisque|quand|tandis|notamment|sont|était|étaient|sera|seront|être|avoir|peut|peuvent|doit|doivent|permet|permettent|permettant|permettre|fait|font|tous|tout|toute|toutes|même|mêmes|bien|encore|the|and|with|from|that|which|into|their|without|through|such|than|each|between|under|where|when|until|about|them|those|this|these|despite|while|whose|also|its|after|before|other|others|another|both|most|more|less|only|same|being|been|have|must|will|would|could|should|lets|allows|allow|over|onto|upon|within|because|since|either|neither|whether|some|many|every|very|just|even|then|once|like|unlike|using|including|whereas|although|though|instead|rather|well)$/i;
  const FIN_PHRASE = /(?<!(?:^|[\s(])[A-Z])(?<!\bInc)[.!?](?=\s|$)/g;
  // « Sigle de X. » seul ne dit pas ce que c'est : la phrase suivante commence sur la même ligne.
  const SIGLE = /^(?:Sigle|Acronyme|Abréviation|Acronym|Abbreviation|Initialism|Short) (?:de|du|d['’]|pour|for|of)[^.:,]*\.$/;
  const resume = (t, n = 84) => {
    t = String(t || '').replace(/'/g, '’').replace(/\s*(\.\.\.|…)$/, '');
    if (t.length <= n) return t === '' ? '' : /[.!?)»]$/.test(t) ? t : `${t}…`;
    // Une phrase entière qui tient, même courte, vaut mieux qu'une coupe : pas de points de suspension.
    const fin = Math.max(...[...t.matchAll(FIN_PHRASE)].map((m) => m.index).filter((i) => i <= n));
    const phrase = fin > n * 0.3 ? t.slice(0, fin + 1) : '';
    if (phrase && !SIGLE.test(phrase)) return phrase;
    let s = t.slice(0, n + 1);
    s = s.slice(0, Math.max(s.lastIndexOf(' '), 1));
    s = s.replace(/[\s,;:(«–-]+$/, '');
    while (MOTS_OUTILS.test(s) && s.lastIndexOf(' ') > n / 2) s = s.slice(0, s.lastIndexOf(' ')).replace(/[\s,;:(«–-]+$/, '');
    if ((s.match(/\(/g) || []).length > (s.match(/\)/g) || []).length && s.lastIndexOf('(') > n / 2) s = s.slice(0, s.lastIndexOf('('));
    // Après un sigle, un mot isolé (« Protocole… ») n'apprend rien : la phrase du sigle reste seule.
    if (phrase && s.length - phrase.length < 24) return phrase;
    return `${s.replace(/[\s,;:.(«–-]+$/, '')}…`;
  };
  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  // Une référence ne se coupe pas (même règle que lib/templates.mjs, insec) ; à appliquer sur du texte déjà échappé.
  const insec = (html) => html.replace(/\b(?:(?:BIP|BOLT|bLIP|SLIP|RFC|NIP|LUD)[- ]\d+|SHA-(?:1|2|3|224|256|384|512))\b/g, '<span class="insec">$&</span>');
  window.dicoInsec = insec;

  // ------------------------------------------------------------ Thème
  // Deux boutons : l'icône de la barre, et une ligne du menu sur les petits téléphones.
  const themeBtns = d.querySelectorAll('[data-theme-toggle]');
  const sombre = () => root.dataset.theme === 'dark' || (!root.dataset.theme && matchMedia('(prefers-color-scheme: dark)').matches);
  // La barre du navigateur suit aussi : [clair, sombre], sauf sur la couverture, mandarine dans les deux thèmes.
  const teintes = [...d.querySelectorAll('meta[name="theme-color"][media]')];
  const couleurs = teintes.map((m) => m.content);
  const majTheme = () => {
    themeBtns.forEach((b) => {
      const nom = sombre() ? tx('themeClair') : tx('themeSombre');
      if (b.classList.contains('menu-theme')) b.textContent = nom; else b.setAttribute('aria-label', nom);
    });
    if (root.dataset.theme) teintes.forEach((m) => { m.content = couleurs[sombre() ? 1 : 0]; });
  };
  majTheme();
  themeBtns.forEach((b) => b.addEventListener('click', () => {
    const t = sombre() ? 'light' : 'dark';
    root.dataset.theme = t;
    try { localStorage.setItem('theme', t); } catch {}
    majTheme();
  }));

  // Safari iOS n'applique :active au toucher que si la page écoute touchstart.
  d.addEventListener('touchstart', () => {}, { passive: true });

  // ------------------------------------------------------------ Barre : se cache en descendant, revient en remontant
  const barre = d.querySelector('[data-barre]');
  let dernierY = scrollY;
  let enAttente = false;
  // Défilement causé par le focus (Tab, Maj+Tab) : la barre garde son état. La page a placé l'élément d'après
  // --haut ; si la barre revenait à ce moment, elle pousserait la pile collante sur lui.
  let gelFocus = 0;
  const majBarre = () => {
    enAttente = false;
    const y = scrollY;
    if (performance.now() < gelFocus) {
      // En haut de page, la barre est toujours là.
      if (y <= 200) barre.classList.remove('est-cachee');
    } else {
      const cacher = y > 200 && y > dernierY + 4 && !d.querySelector('dialog[open]');
      if (cacher) barre.classList.add('est-cachee');
      else if (y < dernierY - 4 || y <= 200) barre.classList.remove('est-cachee');
    }
    root.style.setProperty('--haut', barre.classList.contains('est-cachee') ? '0px' : `${barre.offsetHeight}px`);
    barre.classList.toggle('est-defilee', y > 0);
    dernierY = y;
  };
  if (barre) {
    addEventListener('scroll', () => { if (!enAttente) { enAttente = true; requestAnimationFrame(majBarre); } }, { passive: true });
    // Rotation : la hauteur de la barre change, les éléments collants suivent tout de suite.
    addEventListener('resize', () => requestAnimationFrame(majBarre), { passive: true });
    barre.addEventListener('focusin', () => { barre.classList.remove('est-cachee'); root.style.setProperty('--haut', `${barre.offsetHeight}px`); });
    d.addEventListener('focusin', (e) => { if (!barre.contains(e.target)) gelFocus = performance.now() + 250; });
  }
  // ------------------------------------------------------------ Apparitions, une fois
  const aVoir = d.querySelectorAll('.feuilleter, .categories');
  for (const el of aVoir) {
    const enfants = el.matches('.feuilleter') ? el.querySelectorAll('.blocs li') : el.querySelectorAll('.index-ligne');
    // Décalage plafonné : au-delà de douze lignes, tout arrive ensemble.
    enfants.forEach((c, i) => c.style.setProperty('--k', Math.min(i, 12)));
  }
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) if (e.isIntersecting) { e.target.classList.add('vu'); io.unobserve(e.target); }
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.05 });
    aVoir.forEach((el) => io.observe(el));
  } else aVoir.forEach((el) => el.classList.add('vu'));
  // La loupe de la barre s'efface tant que le champ de la couverture est à l'écran.
  const champCouv = d.querySelector('.couv-recherche, .cherche-form');
  if (barre && champCouv && 'IntersectionObserver' in window) {
    new IntersectionObserver(([e]) => barre.classList.toggle('champ-visible', e.isIntersecting), { rootMargin: `-${barre.offsetHeight}px 0px 0px 0px` }).observe(champCouv);
  }

  // ------------------------------------------------------------ Boucles vidéo : lues seulement à l'écran, jamais en mouvement réduit
  const boucles = d.querySelectorAll('video[data-boucle]');
  if (boucles.length && 'IntersectionObserver' in window) {
    const iov = new IntersectionObserver((entries) => {
      for (const e of entries) {
        if (e.isIntersecting && !reduit.matches) e.target.play().catch(() => {});
        else e.target.pause();
      }
    }, { threshold: 0.25 });
    boucles.forEach((v) => iov.observe(v));
  }

  // ------------------------------------------------------------ Blocs plus larges que la colonne (code, schéma, tableau, formule) :
  // un filet de la couleur des liens au bord droit tant qu'il reste à voir, et le défilement au clavier.
  const larges = d.querySelectorAll('.prose pre, .prose .figure-cadre, .prose .table-scroll, .prose .katex-display');
  // Un dépassement qui ne mord que sur la marge intérieure droite ne cache rien : pas de filet.
  const aSuivre = (el) => el.classList.toggle('a-suivre', el.scrollWidth - el.clientWidth - el.scrollLeft > Math.max(2, (parseFloat(getComputedStyle(el).paddingRight) || 0) - 1));
  // Un bloc qui défile prend le focus (les flèches le parcourent) ; un bloc qui tient entier ne s'ajoute pas au chemin de Tab.
  const mesurer = (el) => { aSuivre(el); if (el.scrollWidth - el.clientWidth > 2) el.tabIndex = 0; else el.removeAttribute('tabindex'); };
  larges.forEach((el) => { mesurer(el); el.addEventListener('scroll', () => aSuivre(el), { passive: true }); });
  if (larges.length) {
    addEventListener('resize', () => larges.forEach(mesurer), { passive: true });
    // La police à chasse fixe arrive après le premier calcul : on recompte une fois chargée.
    d.fonts?.ready.then(() => larges.forEach(mesurer));
    addEventListener('load', () => larges.forEach(mesurer));
  }

  // ------------------------------------------------------------ Renvois entrants repliés au-delà de 8
  for (const ul of d.querySelectorAll('[data-repliable]')) {
    const n = ul.children.length;
    const limite = 8;
    if (n <= limite) continue;
    ul.classList.add('replie');
    const b = d.createElement('button');
    b.type = 'button';
    b.className = 'cites-plus';
    b.setAttribute('aria-expanded', 'false');
    b.textContent = tx('voirAutres', { n: n - limite });
    b.addEventListener('click', () => {
      ul.classList.remove('replie');
      b.remove();
      ul.children[limite]?.querySelector('a')?.focus();
    });
    ul.after(b);
  }

  // ------------------------------------------------------------ Citer, et garder les derniers mots consultés
  const citer = d.querySelector('[data-citer]');
  const reference = d.querySelector('[data-citation]')?.dataset.citation || '';
  if (citer) {
    citer.hidden = false;
    const confirmer = (ok) => {
      if (ok) {
        if (citer.nextElementSibling?.matches('.citer-secours')) citer.nextElementSibling.remove();
        citer.style.minWidth = `${citer.offsetWidth}px`;
        citer.textContent = tx('copiee');
        setTimeout(() => { citer.textContent = tx('citer'); citer.style.minWidth = ''; }, 2400);
        return;
      }
      // Copie refusée : la citation s'affiche sous le bouton, sélectionnée, à copier à la main (le bouton garde sa taille).
      let s = citer.nextElementSibling?.matches('.citer-secours') ? citer.nextElementSibling : null;
      if (!s) { s = d.createElement('span'); s.className = 'citer-secours'; citer.after(s); }
      s.innerHTML = `${esc(tx('copiez'))}<span class="citer-texte">${esc(reference)}</span>`;
      const r = d.createRange();
      r.selectNodeContents(s.lastChild);
      getSelection().removeAllRanges();
      getSelection().addRange(r);
    };
    const secours = () => {
      const t = d.createElement('textarea');
      t.value = reference;
      t.setAttribute('readonly', '');
      t.style.position = 'fixed';
      t.style.opacity = '0';
      d.body.append(t);
      t.select();
      let ok = false;
      try { ok = d.execCommand('copy'); } catch {}
      t.remove();
      confirmer(ok);
    };
    citer.addEventListener('click', () => {
      if (navigator.clipboard?.writeText) navigator.clipboard.writeText(reference).then(() => confirmer(true), secours);
      else secours();
    });
  }

  // ------------------------------------------------------------ Schémas : agrandis en plein écran au clic ou au toucher
  d.addEventListener('click', (e) => {
    // L'image elle-même, ou le lien « Agrandir le schéma » sous la figure : la même loupe.
    const a = e.target.closest('.prose .figure-cadre a, .prose .figure-ouvrir');
    const img = a?.closest('.figure')?.querySelector('img');
    if (!a || !img || e.metaKey || e.ctrlKey) return;
    e.preventDefault();
    const loupe = d.createElement('dialog');
    loupe.className = 'loupe';
    loupe.innerHTML = `<div class="loupe-panneau"><div class="loupe-tete"><p class="loupe-legende">${esc(img.alt || tx('schema'))}${a.closest('.figure')?.querySelector('.figure-credit') ? `<span class="figure-credit">${esc(a.closest('.figure').querySelector('.figure-credit').textContent)}</span>` : ''}</p><p class="loupe-boutons"><button class="recherche-fermer" type="button" data-zoom aria-pressed="false">${tx('agrandir')}</button> <button class="recherche-fermer" type="button" data-fermer>${tx('fermer')}</button></p></div><div class="loupe-zone"><img src="${esc(a.getAttribute('href'))}" alt="${esc(img.alt || '')}"></div></div>`;
    d.body.append(loupe);
    loupe.querySelector('[data-fermer]').addEventListener('click', () => loupe.close());
    // Ajusté à la largeur d'abord ; « Agrandir » double la taille (et le pincement reste possible).
    loupe.querySelector('[data-zoom]').addEventListener('click', (ev) => {
      const z = loupe.classList.toggle('loupe--zoom');
      ev.currentTarget.textContent = z ? tx('ajuster') : tx('agrandir');
      ev.currentTarget.setAttribute('aria-pressed', String(z));
    });
    loupe.addEventListener('close', () => { loupe.remove(); a.focus({ preventScroll: true }); });
    loupe.showModal();
  });

  // ------------------------------------------------------------ Changer de catégorie
  d.querySelector('[data-cat-choix]')?.addEventListener('change', (e) => { location.href = e.target.value; });

  // ------------------------------------------------------------ Barre A–Z : la lettre courante visible sur téléphone
  // On centre la lettre courante en faisant défiler la barre elle-même (scrollIntoView déplacerait aussi la page).
  // Centre un élément dans sa rangée qui défile (offsetLeft ne convient pas : les puces ont leur propre repère).
  const centrer = (rangee, el) => { rangee.scrollLeft += el.getBoundingClientRect().left - rangee.getBoundingClientRect().left - rangee.clientWidth / 2 + el.offsetWidth / 2; };
  const courante = d.querySelector('.index-az a[aria-current]');
  if (courante) {
    const ol = courante.closest('ol');
    centrer(ol, courante);
  }
  const motCourant = d.querySelector('[data-mot]');
  // Une liste par langue : un mot lu en français n'a pas la même adresse en anglais.
  const cleDerniers = `derniers-${root.lang || 'fr'}`;
  const lireDerniers = () => { try { return JSON.parse(localStorage.getItem(cleDerniers) || '[]'); } catch { return []; } };
  if (motCourant) {
    try {
      const liste = lireDerniers().filter((m) => m[0] !== motCourant.dataset.mot);
      liste.unshift([motCourant.dataset.mot, motCourant.dataset.titre]);
      localStorage.setItem(cleDerniers, JSON.stringify(liste.slice(0, 8)));
    } catch {}
  }

  // ------------------------------------------------------------ Carte d'aperçu au survol des renvois (souris et clavier)
  if (d.querySelector('a[data-apercu]') && matchMedia('(hover: hover)').matches) {
    const carte = d.createElement('div');
    carte.className = 'carte-apercu';
    carte.setAttribute('role', 'tooltip');
    carte.id = 'carte-apercu';
    carte.hidden = true;
    d.body.append(carte);
    let minuteur = 0;
    let lien = null;
    const montrer = (a) => {
      // Le focus ou la souris passe à un autre lien : l'ancienne carte part tout de suite, elle ne couvre jamais le nouveau.
      if (lien && lien !== a) cacher();
      clearTimeout(minuteur);
      minuteur = setTimeout(() => {
        lien = a;
        carte.innerHTML = `<p class="carte-nom">${esc(a.dataset.apercuNom || a.querySelector('.reperes-nom')?.textContent || a.textContent)}</p><p class="carte-cat">${esc(a.dataset.apercuCat || '')}</p><p class="carte-desc">${insec(esc(a.dataset.apercu.replace(/'/g, '’').replace(/\.\.\./g, '…')))}</p>`;
        carte.hidden = false;
        a.setAttribute('aria-describedby', 'carte-apercu');
        const r = a.getBoundingClientRect();
        const w = carte.offsetWidth;
        const x = Math.min(Math.max(12, r.left), innerWidth - w - 12);
        const dessous = r.bottom + carte.offsetHeight + 16 < innerHeight;
        carte.style.left = `${x}px`;
        carte.style.top = `${dessous ? r.bottom + 10 : r.top - carte.offsetHeight - 10}px`;
        carte.classList.toggle('carte-apercu--haut', !dessous);
      }, 280);
    };
    const cacher = () => { clearTimeout(minuteur); carte.hidden = true; lien?.removeAttribute('aria-describedby'); lien = null; };
    d.addEventListener('pointerover', (e) => { const a = e.target.closest('a[data-apercu]'); if (a) montrer(a); });
    d.addEventListener('pointerout', (e) => { const a = e.target.closest('a[data-apercu]'); if (a && !a.contains(e.relatedTarget)) cacher(); });
    d.addEventListener('focusin', (e) => { const a = e.target.closest('a[data-apercu]'); if (a) montrer(a); else cacher(); });
    d.addEventListener('keydown', (e) => { if (e.key === 'Escape') cacher(); });
    addEventListener('scroll', cacher, { passive: true });
  }

  // ------------------------------------------------------------ Transitions entre pages
  // Un nom cliqué (liste, renvoi, mot du jour) devient la vedette de la page suivante ;
  // « précédent / suivant » tourne la page. Le type est relu par le script en tête de page.
  d.addEventListener('click', (e) => {
    const a = e.target.closest('a[href^="/"]');
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target) return;
    root.classList.remove('vt-tour');
    d.querySelectorAll('[style*="view-transition-name"]').forEach((el) => el.style.removeProperty('view-transition-name'));
    if (a.dataset.turn) {
      try { sessionStorage.setItem('vt', a.dataset.turn === 'next' ? 'suivant' : 'precedent'); } catch {}
      root.classList.add('vt-tour');
      return;
    }
  });
  addEventListener('pageshow', () => {
    root.classList.remove('vt-tour');
    d.querySelectorAll('[style*="view-transition-name"]').forEach((el) => el.style.removeProperty('view-transition-name'));
  });
  // Flèches du clavier : mot précédent ou suivant dans l'ordre du livre ; dans un bloc qui défile en largeur
  // (code, schéma), focus ou dernier clic dedans, elles le font défiler.
  const dansDefileur = (el) => {
    for (; el && el !== d.body && el.nodeType === 1; el = el.parentElement) {
      if (el.scrollWidth > el.clientWidth + 1 && /auto|scroll/.test(getComputedStyle(el).overflowX)) {
        const r = el.getBoundingClientRect();
        return r.bottom > 0 && r.top < innerHeight;
      }
    }
    return false;
  };
  let dernierAppui = null;
  d.addEventListener('pointerdown', (e) => { dernierAppui = e.target; }, { passive: true });
  d.addEventListener('keydown', (e) => {
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    if (e.target.closest('input, textarea, select, [contenteditable], [role="slider"], dialog')) return;
    if ((e.key === 'ArrowLeft' || e.key === 'ArrowRight') && (dansDefileur(e.target) || (e.target === d.body && dansDefileur(dernierAppui)))) return;
    const sens = e.key === 'ArrowLeft' ? 'prev' : e.key === 'ArrowRight' ? 'next' : null;
    if (!sens) return;
    const a = d.querySelector(`.reperes a[data-turn="${sens}"]`);
    if (a) { e.preventDefault(); a.click(); }
  });

  // ------------------------------------------------------------ Recherche : index et moteur
  // Sans accent ni casse, ligatures ouvertes : « NŒUD », « nœud » et « noeud » se cherchent pareil.
  const norm = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/œ/g, 'oe').replace(/æ/g, 'ae');
  // Chaque caractère non alphanumérique devient une espace. Seules les ligatures changent la longueur (voir `dansTitre`).
  const plat = (s) => norm(s).replace(/[^a-z0-9]/g, ' ');
  // « 2 016 blocs » et « 2016 blocs » se cherchent pareil.
  const milliers = (s) => s.replace(/\b\d{1,3}(?:[ \u00a0\u202f]\d{3})+\b/g, (n) => n.replace(/\D/g, ''));
  const simple = (s) => plat(milliers(s)).replace(/ +/g, ' ').trim();
  const compact = (s) => plat(s).replace(/ +/g, '');
  // Singulier et pluriel ramenés à la même forme, en français et en anglais : « clés » et « clé », « canaux » et « canal », « addresses » et « address ».
  const racine = (m) => {
    if (m.length < 4 || /\d/.test(m)) return m;
    let r = /eaux$/.test(m) ? m.slice(0, -1) : /aux$/.test(m) && m.length > 4 ? `${m.slice(0, -3)}al` : m.replace(/([^s])s$/, '$1');
    if (r.length > 4) r = r.replace(/e$/, '');
    return r.length > 3 ? r.replace(/y$/, 'i') : r;
  };
  const racines = (s) => s.split(' ').map(racine).join(' ');

  // Les lettres du sigle se suivent, dans l'ordre, dans son développé (« CLN », « CORE LIGHTNING » ; « TX », « TRANSACTION »).
  const estSigle = (sigle = '', nom) => {
    const l = sigle.replace(/[0-9x]/g, '');
    if (!l || l.includes(' ') || l[0] !== nom[0]) return false;
    let k = 0;
    for (const c of nom) if (c === l[k]) k++;
    return k === l.length;
  };

  // Deux fichiers : les noms d'abord (légers, ils suffisent aux premiers résultats), puis les résumés.
  let index = null;
  let chargement = null;
  const lireJson = (u) => fetch(u).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); });
  const charger = () => {
    chargement ||= Promise.all([
      lireJson(`${B}/recherche.json`),
      lireJson(`${B}/tranche.json`).catch(() => ({ renvois: [] })),
    ]).then(([j, tranche]) => {
      index = j.terms.map(([title, slug, cat, alt, lang, officiel = ''], i) => {
        const morceaux = (x) => { const p = x.split(' - ').map(simple).filter(Boolean); return { tete: p[0], suite: p.slice(1) }; };
        const { tete, suite } = morceaux(title);
        const titre = simple(title);
        // Un titre composé porte un second nom (« DLP - DISCRETE LOGARITHM PROBLEM », dont DLP est le sigle)
        // ou une précision (« FEE RATE - LIGHTNING ») : seul le nom vaut un titre exact.
        const noms = new Set(suite.filter((p) => estSigle(tete, p)));
        for (const n of alt.split(' · ')) {
          const m = morceaux(n);
          if (m.tete) [simple(n), m.tete, ...m.suite.filter((p) => estSigle(m.tete, p))].forEach((x) => noms.add(x));
        }
        noms.delete(titre);
        return {
          i, title, slug, alt, desc: '', lang, officiel, po: simple(officiel),
          cat: j.categories[cat] || ['', ''],
          poids: tranche.renvois?.[i] || 0,
          pt: plat(title), ct: compact(title), titre, tete, rt: ` ${racines(titre)} `, rtete: ` ${racines(tete || '')} `,
          // Les autres noms bout à bout, pour les parcourir d'un coup.
          noms: [...noms], rnoms: [...noms].map(racines), tnoms: [...noms].map((n) => ` ${n} `).join('|'), trnoms: [...noms].map((n) => ` ${racines(n)} `).join('|'), pd: '',
        };
      });
      index.categories = j.categories;
      index.resumes = j.resumes;
      return index;
    }).catch((e) => { chargement = null; throw e; });
    return chargement;
  };
  let description = null;
  const decrire = () => {
    description ||= charger().then(() => lireJson(index.resumes)).then((l) => {
      index.forEach((t, i) => { t.desc = l[i] || ''; t.pd = plat(milliers(t.desc)); });
      index.decrit = true;
      return index;
    }).catch((e) => { description = null; throw e; });
    return description;
  };
  // L'index complet, résumés compris (accueil).
  window.dicoIndex = decrire;

  // Distance entre deux mots, deux lettres voisines inversées comptant pour une seule faute (« ligthning »).
  // Trois lignes de calcul réutilisées : le vocabulaire entier se compare à chaque frappe.
  const rangs = [0, 1, 2].map(() => new Uint8Array(200));
  const lev = (a, b, max) => {
    const la = a.length;
    const lb = b.length;
    if (Math.abs(la - lb) > max || lb > 199) return max + 1;
    let [avant, prev, cur] = rangs;
    for (let j = 0; j <= lb; j++) prev[j] = j;
    for (let i = 1; i <= la; i++) {
      cur[0] = i;
      let best = i;
      const ca = a.charCodeAt(i - 1);
      for (let j = 1; j <= lb; j++) {
        const cb = b.charCodeAt(j - 1);
        let v = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca === cb ? 0 : 1));
        if (i > 1 && j > 1 && ca === b.charCodeAt(j - 2) && a.charCodeAt(i - 2) === cb) v = Math.min(v, avant[j - 2] + 1);
        cur[j] = v;
        if (v < best) best = v;
      }
      if (best > max) return max + 1;
      [avant, prev, cur] = [prev, cur, avant];
    }
    return prev[lb];
  };
  // Chaque mot absent de connus (mot → poids), remplacé par le mot connu le plus proche.
  const rapprocher = (mots, connus) => mots.map((m) => {
    if (m.length < 3 || /^\d+$/.test(m) || VIDES.has(m) || connus.has(m)) return m;
    const max = m.length < 5 ? 1 : m.length < 9 ? 2 : 3;
    let choix = m;
    let note = Infinity;
    for (const [v, poids] of connus) {
      const dist = lev(m, v, max);
      if (dist > max) continue;
      // À distance égale : la même initiale d'abord, puis le mot le plus cité.
      const n = dist + (v[0] === m[0] ? 0 : 0.8) - Math.min(poids, 200) / 1000;
      if (n < note) { note = n; choix = v; }
    }
    return choix;
  });
  // Le vocabulaire du dictionnaire : les mots de ses titres et de ses autres noms.
  let vocabulaire = null;
  const corriger = (mots) => {
    if (!vocabulaire) {
      vocabulaire = new Map();
      for (const t of index) for (const n of [t.titre, ...t.noms]) for (const m of n.split(' ')) if (m.length > 2) vocabulaire.set(m, Math.max(vocabulaire.get(m) || 0, t.poids));
    }
    return rapprocher(mots, vocabulaire);
  };

  // Rang d'un terme, du plus fort au plus faible : nom exact (titre, terme anglais ou français), nom exact au
  // singulier ou au pluriel, mot entier du titre ou d'un autre nom, début de mot, puis milieu de mot et résumé,
  // gardés seulement quand les rangs forts donnent peu de résultats. Fautes de frappe en dernier recours.
  // À rang voisin, le terme le plus cité par les autres définitions passe devant.
  // Ce que le lecteur tape, et le terme du dictionnaire qu'il cherche (nom français, présent dans les deux langues) :
  // ce terme passe devant les titres qui ne font que contenir le mot.
  const PHRASE = 'phrase de recuperation';
  const VISES = {
    adresse: 'adresse de reception', adresses: 'adresse de reception', address: 'adresse de reception', addresses: 'adresse de reception',
    frais: 'frais de transaction', fee: 'frais de transaction', fees: 'frais de transaction', hash: 'fonction de hachage', hashes: 'fonction de hachage',
    signature: 'signature numerique', signatures: 'signature numerique', canal: 'canal de paiement', channel: 'canal de paiement', channels: 'canal de paiement',
    lightning: 'lightning network', ln: 'lightning network', merkle: 'arbre de merkle', btc: 'bitcoin', tx: 'transaction', sat: 'satoshi', sats: 'satoshi',
    mnemonic: PHRASE, mnemonique: PHRASE, 'seed phrase': PHRASE, 'recovery phrase': PHRASE, 'backup phrase': PHRASE, 'seed words': PHRASE,
    'phrase secrete': PHRASE, 'phrase mnemotechnique': PHRASE, '12 mots': PHRASE, '24 mots': PHRASE, '12 words': PHRASE, '24 words': PHRASE,
    l2: 'surcouche', 'layer 2': 'surcouche', 'second layer': 'surcouche', 'couche 2': 'surcouche', 'seconde couche': 'surcouche', 'deuxieme couche': 'surcouche',
    'tour de guet': 'tour de garde', multisignature: 'multisig', 'multi signature': 'multisig', 'multi signatures': 'multisig',
    'monnaie rendue': 'change', 'rendu de monnaie': 'change', 'bloc genesis': 'genese', 'bloc de genese': 'genese',
  };
  // Mot à mot, de l'anglais ou d'une forme courante vers le français du dictionnaire.
  const SYNONYMES = {
    wallet: 'portefeuille', seed: 'graine', key: 'cle', keys: 'cles', clef: 'cle', clefs: 'cles', address: 'adresse', fee: 'frais', fees: 'frais',
    block: 'bloc', mining: 'minage', miner: 'mineur', node: 'noeud', channel: 'canal', privacy: 'confidentialite', hash: 'hachage',
  };
  // Mots qui ne disent rien du terme cherché : « c'est quoi un utxo », « what is a utxo ».
  const VIDES = new Set('a an the of in on for to is are what how does do and or le la les l un une des du de d en au aux et ou est ce c qu que quoi qui quel quelle comment pourquoi sur dans avec pour definition signifie fonctionne mean means work works'.split(' '));
  function chercher(q, { cat = '', limite = 60, brut = false } = {}) {
    // « bip32 », « BIP 32 », « bip-0032 » : la forme du dictionnaire, BIP-0032.
    const bip = q.trim().match(/^bip\s*-?\s*(\d{1,4})$/i);
    if (bip) q = `BIP-${bip[1].padStart(4, '0')}`;
    const pq = simple(q);
    if (!pq || !index) return { res: [], approx: false, total: 0, tous: [] };
    const cq = pq.replace(/ /g, '');
    const mots = pq.split(' ');
    const rq = racines(pq);
    const mot = ` ${pq} `;
    const rmot = ` ${rq} `;
    // Où passe la requête dans le titre, au singulier comme au pluriel : la partie écrite à l'encre.
    const place = (t) => {
      // Le mot entier d'abord, puis un début de mot, puis l'autre nombre, enfin n'importe où.
      let at = ` ${t.pt} `.indexOf(mot);
      if (at < 0) at = ` ${t.pt}`.indexOf(` ${pq}`);
      if (at > -1) return { at, len: pq.length };
      const m = [...t.pt.matchAll(/[a-z0-9]+/g)];
      const r = rq.split(' ');
      const k = m.findIndex((_, i) => r.every((x, j) => m[i + j] && racine(m[i + j][0]) === x));
      return k < 0 ? { at: t.pt.indexOf(pq), len: pq.length } : { at: m[k].index, len: m[k + r.length - 1].index + m[k + r.length - 1][0].length - m[k].index };
    };
    // Un mot commence là : au début du texte ou après une espace.
    const enTete = (texte, m) => texte.startsWith(m) || texte.includes(` ${m}`);
    const rangFort = (t) => {
      if (t.titre === pq || t.tete === pq) return 10;
      if (t.rt === rmot || t.rtete === rmot) return 9.8;
      if (t.noms.includes(pq)) return 9.5;
      if (t.rnoms.includes(rq)) return 9.3;
      if (t.po === pq) return 8.1;
      // Un mot entier : le plus cité remonte (« hash » : FONCTION DE HACHAGE avant PAYMENT HASH).
      const cite = Math.min(t.poids, 60) / 100;
      if (t.rt.startsWith(rmot)) return 8.5 + cite;
      if (t.rt.includes(rmot)) return 8.2 + cite;
      if (t.trnoms.includes(rmot)) return 8 + cite;
      if (t.titre.startsWith(pq)) return 7.5;
      if (cq.length > 1 && t.ct.startsWith(cq)) return 7;
      if (t.pt.includes(` ${pq}`)) return 5;
      if (t.tnoms.includes(` ${pq}`)) return t.noms.some((n) => n.startsWith(pq)) ? 6 : 4;
      if (mots.length > 1 && mots.every((m) => enTete(t.titre, m))) return 4;
      if (mots.length > 1 && mots.every((m) => enTete(t.titre, m) || t.tnoms.includes(` ${m}`))) return 3.8;
      return 0;
    };
    const rangFaible = (t) => {
      // Le nom d'un terme se lit dans la requête (« adresse de change », « multisignature »).
      if (mots.length > 1 && t.titre.length > 2 && !VIDES.has(t.titre) && (rmot.includes(t.rt) || rmot.includes(t.rtete))) return 3 + Math.min(t.rt.length, 20) / 40;
      // Les mots du nom officiel d'une spécification (« hierarchical deterministic wallets » → BIP-0032), entiers :
      // « merkel » n'est pas un début de « Merkelized », c'est une faute à corriger. Le dernier peut être en cours de frappe.
      const officiel = t.po && mots.every((m, i) => (i && i === mots.length - 1 ? enTete(t.po, m) : ` ${t.po} `.includes(` ${m} `)));
      if (officiel && mots.length > 1) return 3.6;
      if (t.ct.length > 4 && cq.startsWith(t.ct)) return 2.5;
      if (t.pt.includes(pq)) return 2;
      if (mots.length > 1 && mots.every((m) => enTete(t.pd, m) || enTete(t.pt, m) || t.tnoms.includes(` ${m}`))) {
        // Plusieurs mots trouvés çà et là : devant, ceux dont un mot cherché est le titre ou un mot du titre (« hd wallet » → HD).
        return 1.5 + mots.filter((m) => enTete(t.pt, m)).length * 0.2 + (mots.includes(t.tete) ? 0.3 : 0);
      }
      return pq.length > 2 && (officiel || enTete(t.pd, pq)) ? 1 : 0;
    };
    const forts = [];
    const faibles = [];
    for (const t of index) {
      if (cat && t.cat[1] !== cat) continue;
      let rang = rangFort(t);
      if (rang) forts.push({ t, rang, ...place(t) });
      else if ((rang = rangFaible(t))) faibles.push({ t, rang, ...place(t) });
    }
    // Le terme visé, puis les synonymes mot à mot : une requête anglaise ou courante cherche aussi sa forme du dictionnaire.
    const ajouter = (autre, note) => {
      const vus = new Map(forts.concat(faibles).map((r) => [r.t.slug, r]));
      for (const r of chercher(autre, { cat, limite: 30, brut: true }).tous) {
        const rang = note(r.rang);
        const deja = vus.get(r.t.slug);
        if (deja) deja.rang = Math.max(deja.rang, rang);
        else (rang >= 8 ? forts : faibles).push({ ...r, rang, ...place(r.t) });
      }
    };
    if (!brut) {
      if (VISES[pq]) ajouter(VISES[pq], (r) => (r >= 9.3 ? 9 : Math.min(r / 2.6, 3.8)));
      const syn = mots.map((m) => SYNONYMES[m] || m).join(' ');
      if (syn !== pq) ajouter(syn, (r) => Math.min(r / 2.6, 3.8));
      // Trouvé seulement comme début d'un autre mot (« satochi », SATOCHIP) : le mot voisin est proposé aussi.
      if (forts.length < 5 && !forts.some((r) => r.rang >= 8) && mots.every((m) => m.length > 6)) {
        const corrige = corriger(mots).join(' ');
        if (corrige !== pq && (forts.length || faibles.length)) ajouter(corrige, (r) => (r >= 9.3 ? 2.8 : 0.9));
      }
    }
    // Rien que des mots vides en trop : la même recherche sans eux.
    const utiles = mots.filter((m) => !VIDES.has(m));
    if (!forts.length && utiles.length && utiles.length < mots.length && !VISES[pq]) {
      const r = chercher(utiles.join(' '), { cat, limite, brut });
      if (r.total && !r.approx) return r;
    }
    // Les correspondances faibles (milieu de mot, résumé) ne viennent que si les fortes sont rares.
    // « cle » : s'il y a assez de noms où c'est un mot entier (CLÉ PUBLIQUE…), on n'y mêle pas les débuts de mot (CLEMENTINE).
    const entiers = forts.filter((r) => r.rang >= 8);
    let res = entiers.length >= 5 ? entiers : forts.length >= 5 ? forts : forts.concat(faibles);
    let approx = false;
    if (!res.length && cq.length > 2 && !brut) {
      approx = true;
      const corrige = corriger(mots).join(' ');
      if (corrige !== pq) res = chercher(corrige, { cat, limite: Infinity }).tous;
      if (!res.length) {
        const max = cq.length < 6 ? 1 : 2;
        for (const t of index) {
          if (cat && t.cat[1] !== cat) continue;
          // Une faute de frappe garde en général la première lettre : on ne propose rien d'autre.
          if (t.ct[0] !== cq[0]) continue;
          const dist = Math.min(lev(cq, t.ct, max), lev(cq, t.ct.slice(0, cq.length), max) + 1);
          if (dist <= max) res.push({ t, rang: -dist, at: -1, len: 0 });
        }
      }
    }
    res.sort((a, b) => b.rang - a.rang || b.t.poids - a.t.poids || a.t.title.length - b.t.title.length || a.t.i - b.t.i);
    return { res: res.slice(0, limite), approx, total: res.length, tous: res };
  }
  window.dicoChercher = (q, o) => decrire().then(() => chercher(q, o));

  // Un rang de la forme cherchée, rapporté au titre écrit : « œ » y compte pour deux lettres.
  const dansTitre = (title, n) => { let i = 0; for (let k = 0; k < n && i < title.length; i++) k += plat(title[i]).length; return i; };
  const surligner = (title, at, len) => {
    title = affiche(title);
    if (at < 0) return esc(title);
    const a = dansTitre(title, at);
    const b = dansTitre(title, at + len);
    return `${esc(title.slice(0, a))}<mark>${esc(title.slice(a, b))}</mark>${esc(title.slice(b))}`;
  };
  const picto = (slug) => `<svg class="picto" aria-hidden="true" focusable="false"><use href="/img/pictos.svg#p-${slug}"/></svg>`;
  // Une définition pas encore traduite : un mot devant son résumé dit qu'il est en français.
  const enLangue = (t) => (t.lang && tx('resumeFr') ? `<span class="en-langue" lang="${root.lang}">${tx('resumeFr')}</span> ` : '');
  // Une ligne de résultat : lien ordinaire sur la page de recherche, option de la liste dans la fenêtre (`option` : son id).
  // Tant que les résumés n'ont pas fini de charger, leur place est tenue : rien ne saute sous le doigt.
  const ligne = ({ t, at, len }, option = '') => `<li class="resultat"${option ? ' role="presentation"' : ''}>
  <a href="${B}/${t.slug}/"${option ? ` role="option" id="${option}" aria-selected="false" tabindex="-1"` : ''}><span class="resultat-nom" data-vt-nom>${surligner(t.title, at, len)}</span> <span class="resultat-infos"><span class="resultat-cat">${picto(t.cat[1])}${esc(t.cat[0])}</span>${t.officiel || t.alt ? ` <span class="resultat-alt"${t.officiel ? ' lang="en"' : ''}>${insec(esc(t.officiel || affiche(t.alt)))}</span>` : ''}</span>${t.desc ? ` <span class="resultat-desc"${t.lang ? ` lang="${t.lang}"` : ''}>${enLangue(t)}${insec(esc(resume(t.desc)))}</span>` : index.decrit ? '' : '<span class="resultat-desc resultat-desc--attente"></span>'}</a></li>`;
  const point = (s) => (/[.!?…]$/.test(s) ? '' : '.');
  const pluriel = (n, [un, plusieurs] = ['', '']) => `${n.toLocaleString(loc)} ${n > 1 ? plusieurs : un}`;
  const jour = () => Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);

  // ------------------------------------------------------------ Fenêtre de recherche
  const dialog = d.getElementById('recherche');
  const champ = dialog?.querySelector('input');
  const liste = dialog?.querySelector('.resultats');
  const pistes = dialog?.querySelector('[data-pistes]');
  const etat = dialog?.querySelector('.recherche-etat');
  const toutVoir = dialog?.querySelector('[data-tout-voir]');
  let actif = -1;
  let enCharge = false;
  let declencheur = null;
  let retour = null;

  function selectionner(i) {
    const items = liste.querySelectorAll('[role="option"]');
    if (!items.length) { actif = -1; champ.removeAttribute('aria-activedescendant'); return; }
    actif = (i + items.length) % items.length;
    items.forEach((el, k) => el.setAttribute('aria-selected', String(k === actif)));
    champ.setAttribute('aria-activedescendant', items[actif].id);
    items[actif].scrollIntoView({ block: 'nearest' });
  }

  // Sans résultat à montrer : les derniers mots, le mot du jour, les lettres et les catégories.
  function suggestions(avecCategories) {
    // Le même mot du jour que l'accueil : parmi les entrées écrites dans la langue de la page.
    const ecrits = index ? index.filter((t) => !t.lang) : [];
    const pool = ecrits.length ? ecrits : index || [];
    const n = pool.length ? pool[jour() % pool.length] : null;
    const h = index ? index[Math.floor(Math.random() * index.length)] : null;
    const lettres = `${'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').map((l) => `<a href="${B}/${T.lettre || 'lettre'}/${l.toLowerCase()}/">${l}</a>`).join('')}<a class="case-bip" href="${B}/${T.categorie || 'categorie'}/bip/">BIP</a>`;
    const derniers = lireDerniers().filter((m) => !motCourant || m[0] !== motCourant.dataset.mot).slice(0, 5);
    const cats = avecCategories && index?.categories ? `<p class="suggestions-sous">${tx('parCategorie')}</p><div class="cats-mini">${[...index.categories].sort((a, b) => a[0].localeCompare(b[0], d.documentElement.lang)).map(([label, slug, chemin]) => `<a href="${chemin}">${picto(slug)}${esc(label)}</a>`).join('')}</div>` : '';
    return `${derniers.length ? `<p>${tx('derniers')} ${derniers.map((m) => `<a class="lien" href="${B}/${esc(m[0])}/">${esc(m[1])}</a>`).join(', ')}${point(derniers.at(-1)[1])}</p>` : ''}${n ? `<p>${tx('motDuJour')} <a class="lien" href="${B}/${n.slug}/">${esc(affiche(n.title))}</a>${point(n.title)} ${tx('auHasard')} <a class="lien" href="${B}/${h.slug}/">${esc(affiche(h.title))}</a>${point(h.title)}</p>` : ''}<p class="suggestions-sous">${tx('parLettre')}</p><div class="abc">${lettres}</div>${cats}`;
  }

  // La liste des résultats et les pistes se remplacent : une seule des deux est à l'écran.
  function montrerPistes(avecCategories) {
    liste.replaceChildren();
    liste.hidden = true;
    toutVoir.hidden = true;
    pistes.innerHTML = suggestions(avecCategories);
    pistes.hidden = false;
    pistes.scrollTop = 0;
    champ.setAttribute('aria-expanded', 'false');
    champ.removeAttribute('aria-activedescendant');
    actif = -1;
  }

  function afficher() {
    const q = champ.value;
    etat.classList.remove('etat-vide');
    if (!q.trim()) { etat.textContent = ''; montrerPistes(false); return; }
    // Connexion lente : les noms ne sont pas encore là, la fenêtre le dit.
    if (!index) { etat.textContent = tx('chargement'); montrerPistes(false); return; }
    const { res, approx, total } = chercher(q);
    if (!res.length) {
      // Les résumés arrivent encore : « aucun mot » serait peut-être faux.
      if (enCharge && !index.decrit) { etat.textContent = tx('chargement'); montrerPistes(false); return; }
      etat.innerHTML = tx('aucun', { q: esc(q.trim()) });
      etat.classList.add('etat-vide');
      montrerPistes(true);
      return;
    }
    etat.textContent = approx ? tx('aucunExact') : total > res.length ? tx('premiers', { total: pluriel(total, T.resultat), n: res.length }) : pluriel(total, T.resultat);
    // La page de recherche montre tous les résultats et les filtre par catégorie.
    toutVoir.hidden = total < 8;
    toutVoir.href = `${dialog.querySelector('form').getAttribute('action')}?q=${encodeURIComponent(q.trim())}`;
    pistes.hidden = true;
    liste.hidden = false;
    liste.innerHTML = res.map((r, i) => ligne(r, `res-${i}`)).join('');
    champ.setAttribute('aria-expanded', 'true');
    selectionner(0);
  }

  // Les noms, puis les résumés : la liste se complète sans perdre la ligne choisie ni le défilement.
  const chercherIci = () => {
    afficher();
    if (index?.decrit || enCharge) return;
    enCharge = true;
    charger()
      .then(() => { if (dialog.open) afficher(); return decrire(); })
      .then(() => {
        enCharge = false;
        if (!dialog.open || !champ.value.trim()) return;
        const [choisi, haut] = [actif, liste.scrollTop];
        afficher();
        if (choisi > 0) selectionner(choisi);
        liste.scrollTop = haut;
      }, () => {
        enCharge = false;
        // Sans les résumés, la recherche marche sur les noms ; sans les noms, elle le dit et réessaie à la frappe suivante.
        if (index) afficher(); else etat.textContent = tx('indexErreur');
      });
  };

  function ouvrir(valeur = '', depuis = null) {
    if (!dialog || dialog.open) return;
    declencheur = depuis;
    retour = d.activeElement !== d.body ? d.activeElement : null;
    champ.value = valeur;
    dialog.showModal();
    champ.focus();
    if (valeur) champ.setSelectionRange(valeur.length, valeur.length);
    chercherIci();
    // La fenêtre s'ouvre depuis le bouton ou le champ qui l'a appelée.
    if (depuis && !reduit.matches && dialog.animate) {
      const a = depuis.getBoundingClientRect();
      const b = dialog.getBoundingClientRect();
      if (b.width && a.width) {
        dialog.animate([
          { transform: `translate(${a.left - b.left}px, ${a.top - b.top}px) scale(${a.width / b.width}, ${Math.max(a.height / b.height, 0.08)})`, opacity: 0.4 },
          { transform: 'none', opacity: 1 },
        ], { duration: 300, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' });
        dialog.style.transformOrigin = '0 0';
      }
    }
  }
  window.dicoOuvrirRecherche = ouvrir;

  if (dialog) {
    champ.addEventListener('input', chercherIci);
    champ.addEventListener('keydown', (e) => {
      // Échap ferme la fenêtre d'un coup (un champ « search » se contenterait d'effacer son texte).
      if (e.key === 'Escape') { e.preventDefault(); dialog.close(); return; }
      if (e.key === 'ArrowDown') { e.preventDefault(); selectionner(actif + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); selectionner(actif - 1); }
      else if (e.key === 'Enter') {
        if (!champ.value.trim()) { e.preventDefault(); return; }
        const a = liste.querySelectorAll('.resultat a')[Math.max(actif, 0)];
        if (a) { e.preventDefault(); a.click(); }
      }
    });
    liste.addEventListener('mousemove', (e) => {
      const li = e.target.closest('.resultat');
      if (!li) return;
      const i = [...liste.querySelectorAll('.resultat')].indexOf(li);
      if (i !== actif) selectionner(i);
    });
    dialog.addEventListener('click', (e) => {
      if (e.target === dialog || e.target.closest('[data-search-close]')) dialog.close();
    });
    // À la fermeture, le focus revient là où il était (ou au bouton qui a ouvert), s'il est encore visible.
    dialog.addEventListener('close', () => {
      // Ouverte depuis le champ de la couverture : ce qui a été tapé y revient.
      if (declencheur?.matches?.('[data-hero-search]')) declencheur.querySelector('input').value = champ.value;
      [retour, declencheur].find((el) => el?.isConnected && el.getClientRects().length)?.focus?.({ preventScroll: true });
    });
    d.addEventListener('click', (e) => {
      const b = e.target.closest('[data-search-open]');
      if (!b) return;
      e.preventDefault();
      const m = d.getElementById('menu');
      if (m?.open) { m.close(); ouvrir('', d.querySelector('.barre [data-search-open]')); }
      else ouvrir('', b);
    });
    d.addEventListener('keydown', (e) => {
      const k = e.key.toLowerCase();
      if ((k === 'k' && (e.ctrlKey || e.metaKey)) || (k === '/' && !e.target.closest('input, textarea, [contenteditable]'))) {
        e.preventDefault();
        // Sur la page de recherche, le raccourci mène à son propre champ.
        const champPage = d.querySelector('[data-search-page] input');
        if (champPage && !dialog.open) { champPage.focus(); champPage.select(); }
        else if (dialog.open) champ.select(); else ouvrir('', d.querySelector('[data-search-open]'));
      }
    });
    if (/Mac|iPhone|iPad/.test(navigator.platform)) d.querySelectorAll('[data-kbd]').forEach((k) => (k.textContent = '⌘ K'));
    // Le champ de la couverture s'ouvre en fenêtre (plein écran sur téléphone) avec ce qui est déjà tapé.
    const heros = d.querySelector('[data-hero-search]');
    if (heros) {
      // Ouverture au toucher, au clic ou à la première frappe, jamais au simple focus : à la fermeture,
      // le focus revient dans le champ sans rouvrir la fenêtre.
      const input = heros.querySelector('input');
      const ouvrirDepuis = () => { const v = input.value; input.value = ''; ouvrir(v, heros); };
      input.addEventListener('click', ouvrirDepuis);
      // Champ vidé (deuxième Échap, croix du champ « search », dernier caractère effacé) : rien ne s'ouvre.
      input.addEventListener('input', () => { if (input.value) ouvrirDepuis(); });
      heros.addEventListener('submit', (e) => { e.preventDefault(); ouvrirDepuis(); });
    }
    // Préchargement discret de l'index quand on survole un bouton de recherche.
    d.addEventListener('pointerover', (e) => { if (!description && e.target.closest('[data-search-open], [data-hero-search]')) decrire().catch(() => {}); }, { passive: true });
  }

  // ------------------------------------------------------------ Menu (téléphone et tablette)
  const menu = d.getElementById('menu');
  if (menu) {
    d.addEventListener('click', (e) => {
      if (e.target.closest('[data-menu-open]')) { e.preventDefault(); menu.showModal(); }
      else if (e.target === menu || e.target.closest('[data-menu-close]')) menu.close();
    });
    menu.addEventListener('close', () => d.querySelector('[data-menu-open]')?.focus({ preventScroll: true }));
    // Le menu n'existe que sous 1 024 px : une tablette tournée en paysage le referme.
    addEventListener('resize', () => { if (menu.open && matchMedia('(min-width: 1024px)').matches) menu.close(); }, { passive: true });
  }

  // Mots les plus proches à l'orthographe, quand rien ne correspond (404, recherche sans résultat).
  const proches = (q, n, exclus = new Set()) => {
    const cq = compact(q);
    if (cq.length < 2) return [];
    return index
      .filter((t) => !exclus.has(t.slug))
      .map((t) => ({ t, s: Math.min(lev(cq, t.ct, 8), lev(cq, t.ct.slice(0, cq.length), 8) + 1), at: -1 }))
      .filter((r) => r.s <= Math.max(3, Math.floor(cq.length / 2)))
      .sort((a, b) => a.s - b.s || b.t.poids - a.t.poids)
      .slice(0, n);
  };

  // ------------------------------------------------------------ Page de recherche
  const pageForm = d.querySelector('[data-search-page]');
  if (pageForm) {
    const input = pageForm.querySelector('input');
    const sortie = d.querySelector('[data-search-results]');
    const statut = d.querySelector('[data-search-status]');
    const filtres = d.querySelector('[data-filtres]');
    const select = null;
    const params = new URLSearchParams(location.search);
    input.value = params.get('q') || '';
    let cat = params.get('cat') || '';
    let tout = false;
    let qFiltres = null;
    let refaireFiltres = false;
    // Les étiquettes de catégorie montrent combien de résultats chacune contient ; seules celles qui en ont restent.
    const etiquettes = (tous) => {
      // Aucun résultat : pas de rangée de filtres (une pastille « Toutes 0 » seule ne dit rien).
      if (!tous.length) { filtres.innerHTML = ''; return; }
      const n = new Map();
      for (const r of tous) n.set(r.t.cat[1], (n.get(r.t.cat[1]) || 0) + 1);
      const liste = index.categories.filter(([, slug]) => n.has(slug) || slug === cat).sort((a, b) => (n.get(b[1]) || 0) - (n.get(a[1]) || 0));
      // Le filtre choisi reste toujours visible, même au-delà des huit premiers.
      const visibles = tout ? liste : liste.slice(0, 8).concat(liste.slice(8).filter(([, slug]) => slug === cat));
      filtres.innerHTML = `<legend class="masque">${tx('filtrer')}</legend>
        <label class="filtre"><input type="radio" name="cat" value=""${cat ? '' : ' checked'}><span>${tx('toutes')} <b>${tous.length}</b></span></label>
        ${visibles.map(([label, slug]) => `<label class="filtre"><input type="radio" name="cat" value="${slug}"${slug === cat ? ' checked' : ''}><span>${picto(slug)}${esc(label)} <b>${n.get(slug) || 0}</b></span></label>`).join('')}
        ${liste.length > visibles.length ? `<button class="filtre-plus" type="button" data-filtres-plus>+ ${liste.length - visibles.length}</button>` : ''}`;
      if (select) select.innerHTML = `<option value="">${tx('toutes')} (${tous.length})</option>${liste.map(([label, slug]) => `<option value="${slug}"${slug === cat ? ' selected' : ''}>${esc(label)} (${n.get(slug) || 0})</option>`).join('')}`;
    };
    const adresse = (q) => {
      const u = new URL(location.href);
      u.searchParams.set('q', q);
      if (cat) u.searchParams.set('cat', cat); else u.searchParams.delete('cat');
      history.replaceState(null, '', u);
    };
    const pisteLigne = () => `<li class="suggestions-vides">${suggestions(true)}</li>`;
    const lancer = () => {
      const q = input.value;
      adresse(q);
      if (!q.trim()) {
        sortie.innerHTML = '';
        filtres.innerHTML = '';
        qFiltres = null;
        statut.classList.remove('etat-vide');
        statut.textContent = tx('tapez', { n: index.length.toLocaleString(loc) });
        sortie.innerHTML = pisteLigne();
        return;
      }
      // Une seule recherche : les filtres comptent ses résultats et le filtre choisi la découpe, jamais une autre liste.
      const trouve = chercher(q, { limite: 2000 });
      const tousRes = trouve.tous || [];
      // Le filtre choisi n'a plus rien pour la nouvelle requête : retour à « Toutes ».
      if (cat && !tousRes.some((r) => r.t.cat[1] === cat)) { cat = ''; qFiltres = null; adresse(q); }
      // Les filtres ne sont refaits que si la requête change : changer de filtre garde le focus du clavier.
      if (q !== qFiltres || refaireFiltres) {
        const plus = refaireFiltres;
        // Une nouvelle requête repart des huit premiers filtres et de « + N ».
        if (!plus) tout = false;
        etiquettes(tousRes);
        qFiltres = q;
        // Sur téléphone, la rangée défile jusqu'au filtre choisi.
        const choisi = filtres.querySelector('input:checked')?.closest('.filtre');
        if (choisi && filtres.scrollWidth > filtres.clientWidth) centrer(filtres, choisi);
        refaireFiltres = false;
        if (plus) filtres.querySelectorAll('input')[9]?.focus();
      }
      const choisis = cat ? tousRes.filter((r) => r.t.cat[1] === cat) : tousRes;
      const res = choisis.slice(0, 200);
      const { approx } = trouve;
      const total = choisis.length;
      if (!res.length) {
        const p = proches(q, 5);
        statut.innerHTML = tx(p.length ? 'aucunProches' : 'aucunPage', { q: esc(q.trim()) });
        statut.classList.add('etat-vide');
        sortie.innerHTML = p.map((r) => ligne(r)).join('') + pisteLigne();
      } else {
        statut.classList.remove('etat-vide');
        statut.textContent = approx ? tx('aucunExact') : pluriel(total, T.resultat);
        sortie.innerHTML = res.map((r) => ligne(r)).join('');
        // Premier affichage : les rangées arrivent l'une après l'autre (une fois, pas à chaque frappe).
        if (!sortie.dataset.vu) {
          sortie.dataset.vu = '1';
          sortie.querySelectorAll('.resultat').forEach((li, k) => li.style.setProperty('--k', Math.min(k, 12)));
          sortie.classList.add('arrivee');
          setTimeout(() => sortie.classList.remove('arrivee'), 1200);
        }
      }
    };
    // Les noms d'abord, puis les résumés ; la liste ne se refait pas sous un lien qui a le focus.
    let attente = false;
    const preparer = () => {
      if (attente) return;
      attente = true;
      if (!index) statut.textContent = tx('chargement');
      charger().then(() => { lancer(); return decrire(); }).then(() => {
        attente = false;
        sortie.classList.remove('arrivee');
        if (!sortie.contains(d.activeElement)) lancer();
      }, () => { attente = false; if (!index) statut.textContent = tx('indexErreur'); });
    };
    preparer();
    if (!input.value) input.focus();
    input.addEventListener('input', () => { if (index) lancer(); if (!index?.decrit) preparer(); });
    // Un filtre touché à moitié visible au bord de la rangée revient entier dans l'écran.
    const amener = (rangee, el) => {
      const r = el.getBoundingClientRect(), g = rangee.getBoundingClientRect(), m = 16;
      const dx = r.left < g.left + m ? r.left - g.left - m : r.right > g.right - m ? r.right - g.right + m : 0;
      if (dx) rangee.scrollBy({ left: dx, behavior: reduit.matches ? 'auto' : 'smooth' });
    };
    filtres.addEventListener('change', (e) => { cat = e.target.value; amener(filtres, e.target.closest('.filtre')); index && lancer(); });
    filtres.addEventListener('click', (e) => { if (e.target.closest('[data-filtres-plus]')) { tout = true; refaireFiltres = true; index && lancer(); } });
    select?.addEventListener('change', () => { cat = select.value; index && lancer(); });
    pageForm.addEventListener('submit', (e) => { e.preventDefault(); index && lancer(); });
  }

  // ------------------------------------------------------------ 404 : recherche directe sous le champ, prérempli avec l'adresse
  const sugg = d.querySelector('[data-suggestions]');
  if (sugg) {
    const morceau = decodeURIComponent(location.pathname).replace(/^\/+|\/+$/g, '').split('/').pop() || '';
    const q0 = morceau.replace(/[-_]+/g, ' ').replace(/\.html?$/, '');
    const form = d.querySelector('[data-perdu-champ]');
    const champPerdu = form.querySelector('input');
    const liste404 = sugg.querySelector('[data-suggestions-liste]');
    const titre404 = sugg.querySelector('[data-suggestions-titre]');
    if (q0.length > 1 && q0 !== '404') champPerdu.value = q0;
    const montrer404 = () => {
      const q = champPerdu.value;
      if (q.trim().length < 2) { sugg.hidden = true; liste404.innerHTML = ''; return; }
      let { res } = chercher(q, { limite: 5 });
      // Un nom trouvé suffit : on n'y ajoute ni les définitions qui en parlent, ni d'autres mots voisins.
      if (res[0]?.rang >= 8) res = res.filter((r) => r.rang >= 2);
      else if (res.length < 3) {
        const vus = new Set(res.map((r) => r.t.slug));
        res = res.concat(proches(q, 3 - res.length, vus));
      }
      titre404.textContent = q === q0 ? tx('vouliez') : tx('resultats');
      liste404.innerHTML = res.map(({ t }) => `<li><a href="${B}/${t.slug}/"><span class="perdu-nom">${esc(affiche(t.title))}</span>${t.desc ? `<span class="perdu-desc"${t.lang ? ` lang="${t.lang}"` : ''}>${enLangue(t)}${insec(esc(resume(t.desc)))}</span>` : ''}</a></li>`).join('');
      sugg.hidden = !res.length;
    };
    charger().then(() => { montrer404(); return decrire(); }).then(montrer404).catch(() => {});
    champPerdu.addEventListener('input', () => index && montrer404());
    // « Chercher » mène à la première suggestion affichée ; sans suggestion, à la page de recherche ; champ vide : rien.
    form.addEventListener('submit', (e) => {
      const a = !sugg.hidden && liste404.querySelector('a');
      if (a) { e.preventDefault(); a.click(); }
      else if (!champPerdu.value.trim()) e.preventDefault();
    });
  }

  // ------------------------------------------------------------ Spécifications : filtre par statut, par numéro et par mot
  // Les fiches gardent l'ordre des numéros : le filtre masque, il ne reclasse pas.
  const filtreStatut = d.querySelector('[data-filtres-statut]');
  if (filtreStatut) {
    filtreStatut.hidden = false;
    const fiches = [...d.querySelectorAll('.spec[data-statut]')];
    const pucesSpecs = [...d.querySelectorAll('.sous-index--specs a')];
    const series = [...d.querySelectorAll('.serie-bloc')];
    const listeSpecs = d.getElementById('specs-liste');
    const videSpecs = d.querySelector('[data-specs-vide]');
    // Le champ, présent sur les longues séries seulement.
    const formSpecs = d.querySelector('[data-filtre-specs]');
    const champSpecs = formSpecs?.querySelector('input');
    const effacerSpecs = formSpecs?.querySelector('[data-specs-effacer]');
    const aStatut = (f, s) => !s || f.dataset.statut.split(' ').includes(s);

    // Le texte de chaque fiche, lu une seule fois, à la première frappe : titre, résumé, auteurs, termes liés.
    // graphies : chaque mot de la page sous sa forme cherchée, avec ses accents, pour les corrections.
    let lues = null;
    const graphies = new Map();
    const poidsMots = new Map();
    const lire = () => lues ||= fiches.map((el) => {
      const brut = [...el.querySelectorAll('.spec-titre, .spec-resume, .spec-meta dd, .spec-liens a:not(.spec-source, .spec-def)')].map((x) => x.textContent).join(' ');
      for (const m of brut.toLowerCase().match(/[\p{L}\p{N}]{3,}/gu) || []) {
        const k = norm(m);
        if (!graphies.has(k)) graphies.set(k, m);
        poidsMots.set(k, (poidsMots.get(k) || 0) + 1);
      }
      const mots = simple(brut);
      const numero = el.id.replace(/^\D+/, '');
      return { el, numero, sansZeros: String(Number(numero)), mots: ` ${mots} ${racines(mots)} `, titre: compact(el.querySelector('.spec-titre').textContent) };
    });
    // Un mot tapé, au singulier comme au pluriel, et sa traduction : « wallet » trouve « portefeuille », et l'inverse.
    const formes = (m) => [m, racine(m), ...[SYNONYMES[m], ...Object.keys(SYNONYMES).filter((k) => SYNONYMES[k] === m)].filter(Boolean).map(racine)];
    const contient = (f, m) => formes(m).some((x) => f.mots.includes(` ${x}`));
    // « 34 » : 34, 340, 341… ; « 0034 » : le numéro tel qu'il est écrit.
    const estNombre = (m) => /^\d+$/.test(m);
    const aNumero = (f, m) => (m[0] === '0' ? f.numero : f.sansZeros).startsWith(m);
    const trouver = (q) => {
      const toutes = lire();
      // « BIP 340 », « bip-0340 » et « bip340 » : le numéro seul. « bip » sans numéro : toute la liste.
      let mots = simple(q).replace(/\b(?:bip|bolt|blip|nip)s?(?= ?\d)/g, ' ').split(' ').filter((m) => m && !/^(?:bip|bolt|blip|nip)s?$/.test(m));
      const utiles = mots.filter((m) => !VIDES.has(m));
      if (utiles.length) mots = utiles;
      if (!mots.length) return { trouvees: toutes };
      if (mots.every(estNombre)) {
        const parNumero = toutes.filter((f) => mots.some((m) => aNumero(f, m)));
        if (parNumero.length) return { trouvees: parNumero };
      }
      const avec = (liste) => toutes.filter((f) => liste.every((m) => contient(f, m) || (estNombre(m) && aNumero(f, m))));
      let trouvees = avec(mots);
      // « opcat » : OP_CAT.
      const colle = mots.join('');
      if (!trouvees.length && colle.length > 3) trouvees = toutes.filter((f) => f.titre.includes(colle));
      if (trouvees.length) return { trouvees };
      const corriges = mots.map((m) => (toutes.some((f) => contient(f, m)) ? m : rapprocher([m], poidsMots)[0]));
      trouvees = corriges.join() === mots.join() ? [] : avec(corriges);
      return { trouvees, corrige: trouvees.length ? corriges.map((m) => graphies.get(m) || m).join(' ') : '' };
    };

    const filtrer = () => {
      const q = champSpecs?.value.trim() || '';
      const choix = filtreStatut.querySelector('input:checked');
      const s = choix?.value || '';
      const { trouvees, corrige } = q ? trouver(q) : {};
      const gardees = trouvees && new Set(trouvees.map((f) => f.el));
      let n = 0;
      for (const f of fiches) { f.hidden = !aStatut(f, s) || !!gardees && !gardees.has(f); n += !f.hidden; }
      // La rangée des numéros et les séries suivent le filtre : aucune pastille ne mène à une fiche masquée.
      for (const a of pucesSpecs) a.parentElement.hidden = !!d.getElementById(a.hash.slice(1))?.hidden;
      for (const x of series) x.hidden = !x.querySelector('.spec:not([hidden])');
      const rangeeSpecs = pucesSpecs[0]?.closest('nav');
      if (rangeeSpecs) rangeeSpecs.hidden = !n;
      // La page garde la hauteur d'un écran : le champ ne bouge pas quand la liste raccourcit.
      listeSpecs.classList.toggle('est-filtree', !!(q || s));
      if (!formSpecs) return;
      effacerSpecs.hidden = !champSpecs.value;
      formSpecs.querySelector('[data-specs-etat]').innerHTML = n && (q || s) ? tx('specsEtat', { n, doc: T.document?.[n > 1 ? 1 : 0], total: fiches.length }) : '';
      const nomStatut = choix?.parentElement.textContent.trim();
      videSpecs.hidden = !!n && !corrige;
      videSpecs.innerHTML = n && !corrige ? '' : `<p>${tx(corrige ? 'specsCorrige' : s ? 'specsAucunStatut' : 'specsAucun', { q: esc(q), c: esc(corrige || ''), s: esc(nomStatut) })}</p>${n ? '' : `<div class="specs-issues"><button class="bouton" type="button" data-specs-tout>${tx('specsEffacer')}</button>${s && trouvees?.length ? `<button class="lien-bouton" type="button" data-specs-statuts>${tx('specsTousStatuts', { n: trouvees.length })}</button>` : ''}<a class="lien" href="${B}/${T.recherche || 'recherche'}/?q=${encodeURIComponent(q)}">${tx('specsChercher', { q: esc(q) })}</a></div>`}`;
      // L'adresse garde la recherche : elle se partage, et le retour arrière la retrouve.
      history.replaceState(history.state, '', `${location.pathname}${q ? `?q=${encodeURIComponent(q)}` : ''}${q || s ? '' : location.hash}`);
    };
    const tousStatuts = () => { const tous = filtreStatut.querySelector('input[value=""]'); if (tous) tous.checked = true; };
    filtreStatut.addEventListener('change', filtrer);
    if (formSpecs) {
      formSpecs.hidden = false;
      const vider = () => { champSpecs.value = ''; filtrer(); champSpecs.focus(); };
      champSpecs.addEventListener('input', () => {
        filtrer();
        // Sur téléphone, le clavier prend la moitié de l'écran : le champ monte en haut, les fiches restent en vue.
        const { top } = formSpecs.getBoundingClientRect();
        if (!matchMedia('(max-width: 639px)').matches || top <= 80) return;
        if (barre) { barre.classList.add('est-cachee'); root.style.setProperty('--haut', '0px'); }
        dernierY = top + scrollY - 12;
        scrollTo({ top: dernierY, behavior: 'instant' });
      });
      champSpecs.addEventListener('keydown', (e) => { if (e.key === 'Escape' && champSpecs.value) { e.preventDefault(); vider(); } });
      effacerSpecs.addEventListener('click', vider);
      videSpecs.addEventListener('click', (e) => {
        if (e.target.closest('[data-specs-statuts]')) { tousStatuts(); filtrer(); champSpecs.focus(); }
        else if (e.target.closest('[data-specs-tout]')) { tousStatuts(); vider(); }
      });
      // Entrée mène à la première fiche trouvée.
      formSpecs.addEventListener('submit', (e) => {
        e.preventDefault();
        const premiere = champSpecs.value.trim() && fiches.find((f) => !f.hidden);
        if (!premiere) return;
        premiere.setAttribute('tabindex', '-1');
        premiere.focus({ preventScroll: true });
        premiere.scrollIntoView({ block: 'start', behavior: 'auto' });
      });
      // « Remplacé par BIP-0340 » mène à une fiche que le filtre masque : le filtre s'efface.
      addEventListener('hashchange', () => {
        const f = d.getElementById(decodeURIComponent(location.hash.slice(1)));
        if (!f?.hidden || !fiches.includes(f)) return;
        champSpecs.value = '';
        tousStatuts();
        filtrer();
        f.scrollIntoView({ block: 'start', behavior: 'auto' });
      });
      champSpecs.value = new URLSearchParams(location.search).get('q') || champSpecs.value;
    }
    // Un filtre rétabli par l'adresse ou par le navigateur (retour arrière, rechargement).
    if (champSpecs?.value || filtreStatut.querySelector('input:checked')?.value) filtrer();
  }

  // La hauteur de la rangée collante (une ou deux lignes selon la largeur) règle les en-têtes collants et les ancres,
  // sur toute page de liste : sous-groupes d'une lettre, alphabet d'une catégorie ou d'une lettre sans sous-groupes.
  const rangeeCollante = d.querySelector('.sous-index') || d.querySelector('.p-lettre .index-az, .p-cat .index-az, .p-chrono .index-annees');
  if (rangeeCollante) {
    const majRangee = () => root.style.setProperty('--rangee', `${getComputedStyle(rangeeCollante).position === 'sticky' ? rangeeCollante.offsetHeight : 0}px`);
    majRangee();
    if ('ResizeObserver' in window) new ResizeObserver(majRangee).observe(rangeeCollante);
  }
  // ------------------------------------------------------------ Rangée collante d'une liste (sous-groupes d'une lettre, alphabet d'une catégorie) :
  // le groupe lu est marqué, et la rangée le garde en vue.
  const sousIndex = d.querySelector('.liste-bloc .sous-index ul, .liste-bloc .index-az ol');
  if (sousIndex) {
    // Plusieurs lettres peuvent mener au même groupe (« J – L ») : on garde la première.
    const puces = new Map();
    for (const a of sousIndex.querySelectorAll('a')) if (!puces.has(a.hash.slice(1))) puces.set(a.hash.slice(1), a);
    // Chaque groupe (ou année de la chronologie) et l'ancre de sa pastille.
    const titres = [...puces.keys()].map((id) => [d.getElementById(id)?.closest('.groupe, .annee, .spec'), id]).filter(([g]) => g);
    let marque = null;
    const rangee = sousIndex.closest('nav');
    // Une rangée qui ne colle pas (grille des BIP sur grand écran) ne cache rien : elle ne compte pas.
    const hRangee = () => (getComputedStyle(rangee).position === 'sticky' ? rangee.offsetHeight : 0);
    const poser = (puce) => {
      marque?.removeAttribute('aria-current');
      marque = puce;
      puce.setAttribute('aria-current', 'location');
      centrer(sousIndex, puce);
    };
    let figeJusqua = 0;
    // Un clic sur une puce pose le groupe juste sous la rangée : la barre se range pour ne rien masquer.
    sousIndex.addEventListener('click', (e) => {
      const a = e.target.closest('a[href^="#"]');
      const cible = a && d.getElementById(a.hash.slice(1));
      if (!cible || !cible.getClientRects().length || e.metaKey || e.ctrlKey) return;
      e.preventDefault();
      if (barre) { barre.classList.add('est-cachee'); root.style.setProperty('--haut', '0px'); }
      // On mesure le groupe, qui ne colle pas (son en-tête collant peut être poussé en bas du groupe) ;
      // le titre arrive 16 px sous la rangée (8 px de marge haute dans l'en-tête). En bas de page, la position est bornée.
      const groupe = cible.closest('.groupe') || cible;
      const y = Math.min(Math.max(0, groupe.getBoundingClientRect().top + scrollY - hRangee() - 8), d.documentElement.scrollHeight - innerHeight);
      dernierY = y;
      scrollTo({ top: y, behavior: 'auto' });
      history.replaceState(null, '', a.hash);
      // La puce touchée reste marquée, même si un groupe court laisse le suivant entrer dans l'écran.
      poser(a);
      figeJusqua = performance.now() + 400;
      if (!cible.hasAttribute('tabindex')) cible.setAttribute('tabindex', '-1');
      cible.focus({ preventScroll: true });
    });
    const marquer = () => {
      const haut = parseFloat(getComputedStyle(d.documentElement).getPropertyValue('--haut')) || 0;
      // Ombre de la rangée seulement quand elle colle.
      const barreCollante = sousIndex.closest('nav');
      barreCollante.classList.toggle('est-collee', barreCollante.getBoundingClientRect().top <= haut + 1 && scrollY > 0 && barreCollante.parentElement.getBoundingClientRect().top < haut);
      if (performance.now() < figeJusqua) return;
      // Le groupe lu est celui dont le haut a passé le bas de l'en-tête de groupe collant.
      const ligne = haut + hRangee() + 56;
      let actif = null;
      for (const [g, id] of titres) {
        if (!g.getClientRects().length) continue; // fiche masquée par un filtre
        if (g.getBoundingClientRect().top <= ligne) actif = id; else break;
      }
      // Une pastille qui mène déjà au groupe lu reste marquée (lettre touchée d'un groupe « D – G »).
      if (marque && actif && marque.hash.slice(1) === actif) return;
      const puce = actif ? puces.get(actif) : null;
      if (puce === marque) return;
      // Revenu au-dessus du premier groupe : la rangée repart de son début.
      if (!puce) { marque?.removeAttribute('aria-current'); marque = null; sousIndex.scrollLeft = 0; return; }
      poser(puce);
    };
    addEventListener('scroll', () => requestAnimationFrame(marquer), { passive: true });
    addEventListener('resize', () => requestAnimationFrame(marquer), { passive: true });
  }
  if (d.querySelector('.liste')) {
    const haut = d.createElement('button');
    haut.type = 'button';
    haut.className = 'haut';
    haut.textContent = '↑';
    haut.setAttribute('aria-label', tx('haut'));
    haut.hidden = true;
    haut.addEventListener('click', () => { scrollTo({ top: 0, behavior: reduit.matches ? 'auto' : 'smooth' }); d.querySelector('h1')?.focus?.(); });
    d.body.append(haut);
    let piedVisible = false;
    const pied = d.querySelector('.dos');
    // Visible en remontant (quand la barre revient), après le premier écran, jamais sur le pied : il ne cache pas la lecture.
    let repos = 0;
    const majHaut = () => {
      haut.hidden = piedVisible || scrollY < innerHeight || !!barre?.classList.contains('est-cachee');
      clearTimeout(repos);
      if (!haut.hidden) repos = setTimeout(() => { if (d.activeElement !== haut) haut.hidden = true; }, 2500);
    };
    if (pied) new IntersectionObserver(([e]) => { piedVisible = e.isIntersecting; majHaut(); }).observe(pied);
    addEventListener('scroll', () => requestAnimationFrame(majHaut), { passive: true });
  }

  // ------------------------------------------------------------ Présentation de catégorie repliée : « Lire la suite »
  // Téléphone : toute la présentation est repliée ; ailleurs, la suite après la première phrase.
  const suite = d.querySelector('[data-repliable-suite]') || (matchMedia('(max-width: 639px)').matches && d.querySelector('.cat-note-premiere'));
  if (suite) {
    const b = d.createElement('button');
    b.type = 'button';
    b.className = 'lire-suite';
    b.textContent = tx('lireSuite');
    b.setAttribute('aria-expanded', 'false');
    // Le bouton déplie et replie.
    b.addEventListener('click', () => {
      const ouvert = suite.closest('.cat-note').classList.toggle('deplie');
      b.textContent = ouvert ? tx('replier') : tx('lireSuite');
      b.setAttribute('aria-expanded', String(ouvert));
    });
    suite.closest('.cat-note').after(b);
  }
})();
