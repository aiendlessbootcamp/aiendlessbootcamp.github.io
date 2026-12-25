// Prochaine cohorte : premier lundi du mois ; entrée possible jusqu'au 15, sinon mois suivant.
{
  const lundi = (a, m) => { const d = new Date(a, m, 1); d.setDate(1 + (8 - d.getDay()) % 7); return d; };
  const j = new Date(), auj = new Date(j.getFullYear(), j.getMonth(), j.getDate());
  let d = lundi(j.getFullYear(), j.getMonth());
  if (j.getDate() > 15) d = lundi(j.getFullYear(), j.getMonth() + 1);
  const t = d.toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  const txt = d < auj ? `${t}, entrée encore possible jusqu’au 15` : t;
  document.querySelectorAll('[data-cohorte]').forEach(n => { n.textContent = txt; });

  // Filtres du catalogue
  const filtrer = f => {
    document.querySelectorAll('button[data-filtre]').forEach(b => b.setAttribute('aria-pressed', b.dataset.filtre === f));
    document.querySelectorAll('[data-groupe]').forEach(g => { g.hidden = f !== 'tous' && g.dataset.groupe !== f; });
  };
  document.querySelectorAll('[data-filtre]').forEach(b => b.addEventListener('click', () => filtrer(b.dataset.filtre)));

  // Tarifs : un public à la fois
  const offrir = o => {
    document.querySelectorAll('[data-tarif]').forEach(b => b.setAttribute('aria-pressed', b.dataset.tarif === o));
    document.querySelectorAll('[data-offre]').forEach(s => { s.hidden = s.dataset.offre !== o; });
  };
  document.querySelectorAll('[data-tarif]').forEach(b => b.addEventListener('click', () => offrir(b.dataset.tarif)));
  const premier = document.querySelector('[data-tarif]');
  if (premier) offrir(premier.dataset.tarif);

  // Un drapeau ouvre son atelier
  const ouvrir = () => { const d = document.getElementById(location.hash.slice(1)); if (d && d.tagName === 'DETAILS') d.open = true; };
  addEventListener('hashchange', ouvrir); ouvrir();
  document.querySelectorAll('.drapeau.num').forEach(a => a.addEventListener('click', () => {
    const d = document.getElementById(a.getAttribute('href').slice(1)); if (d) d.open = true;
  }));
}
