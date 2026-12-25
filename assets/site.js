// Prochaine cohorte : premier lundi du mois ; entrée possible jusqu'au 15, sinon mois suivant.
{
  const lundi = (a, m) => { const d = new Date(a, m, 1); d.setDate(1 + (8 - d.getDay()) % 7); return d; };
  const j = new Date(), auj = new Date(j.getFullYear(), j.getMonth(), j.getDate());
  let d = lundi(j.getFullYear(), j.getMonth());
  if (j.getDate() > 15) d = lundi(j.getFullYear(), j.getMonth() + 1);
  const t = d.toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  const txt = d < auj ? `${t}, entrée encore possible jusqu’au 15` : t;
  document.querySelectorAll('[data-cohorte]').forEach(n => { n.textContent = txt; });

  const calme = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const monter = (n, i) => {
    n.classList.remove('pret', 'monte'); void n.offsetWidth;
    n.style.setProperty('--i', i); n.classList.add('monte');
    n.querySelectorAll('[data-compte]').forEach(compter);
  };

  // Filtres du catalogue
  const filtrer = f => {
    document.querySelectorAll('button[data-filtre]').forEach(b => {
      b.setAttribute('aria-pressed', b.dataset.filtre === f);
      if (b.dataset.filtre === f) document.getElementById('note-modules').textContent = b.dataset.phrase;
    });
    let i = 0;
    document.querySelectorAll('.produit').forEach(p => {
      p.hidden = f !== 'tous' && p.dataset.famille !== f;
      if (!p.hidden && !calme) monter(p, Math.min(i++, 8));
    });
  };
  document.querySelectorAll('[data-filtre]').forEach(b => b.addEventListener('click', () => filtrer(b.dataset.filtre)));

  // Tarifs : un public à la fois
  let vu = calme;
  const compter = n => {
    const fin = n.dataset.fin ??= n.textContent, total = parseInt(fin.replace(/\D/g, ''), 10);
    if (!total) return;
    const debut = performance.now();
    const pas = t => {
      if (!n.isConnected || n.dataset.debut !== String(debut)) return;
      const p = Math.min(1, (t - debut) / 800);
      n.textContent = p < 1 ? `${Math.max(0, Math.round(total * (1 - (1 - p) ** 3))).toLocaleString('fr-FR')} $` : fin;
      if (p < 1) requestAnimationFrame(pas);
    };
    n.dataset.debut = debut;
    requestAnimationFrame(pas);
  };
  const animer = s => {
    if (calme || !vu || !s) return;
    s.classList.remove('entree'); void s.offsetWidth; s.classList.add('entree');
    s.querySelectorAll('.montant').forEach(compter);
  };
  const offrir = o => {
    document.querySelectorAll('[data-tarif]').forEach(b => b.setAttribute('aria-pressed', b.dataset.tarif === o));
    document.querySelectorAll('[data-offre]').forEach(s => { s.hidden = s.dataset.offre !== o; });
    animer(document.querySelector(`[data-offre="${o}"]`));
  };
  document.querySelectorAll('[data-tarif]').forEach(b => b.addEventListener('click', () => offrir(b.dataset.tarif)));
  const premier = document.querySelector('[data-tarif]');
  if (premier) offrir(premier.dataset.tarif);
  if (premier && !calme) {
    const zone = document.getElementById('tarifs');
    zone.classList.add('attente');
    new IntersectionObserver((e, o) => {
      if (!e[0].isIntersecting) return;
      o.disconnect(); vu = true; zone.classList.remove('attente');
      animer(zone.querySelector('[data-offre]:not([hidden])'));
    }, { rootMargin: '0px 0px -20% 0px' }).observe(zone.querySelector('.cartes'));
  }

  // Le reste de la page monte à mesure qu'on le découvre
  if (!calme) {
    const vue = new IntersectionObserver(es => {
      let i = 0;
      es.forEach(({ isIntersecting, target: n }) => {
        if (!isIntersecting) return;
        vue.unobserve(n);
        if (n.classList.contains('pret')) monter(n, i++);
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('section h2, .buts li, .produit, .nuit .chapo, .mois > li, #questions details, .fin .deux > div, .coches li, .corps details, #certificat p, aside, .suite a').forEach(n => {
      n.classList.add('pret'); vue.observe(n);
    });
    document.addEventListener('animationend', e => { if (e.target.classList.contains('monte') && !e.pseudoElement) e.target.classList.remove('monte'); });
  }

  // Un drapeau ouvre son atelier
  const ouvrir = () => { const d = document.getElementById(location.hash.slice(1)); if (d && d.tagName === 'DETAILS') d.open = true; };
  addEventListener('hashchange', ouvrir); ouvrir();
  document.querySelectorAll('.drapeau.num').forEach(a => a.addEventListener('click', () => {
    const d = document.getElementById(a.getAttribute('href').slice(1)); if (d) d.open = true;
  }));
}
