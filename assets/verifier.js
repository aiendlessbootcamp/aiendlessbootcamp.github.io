// Vérifie un certificat sans publier de nom : data/certificats.json ne contient que des empreintes SHA-256.
// Clé : empreinte du numéro. Champ « nom » : empreinte de « numéro|nom normalisé ».
{
  const f = document.getElementById('verif'), r = document.getElementById('resultat');
  const empreinte = async t => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))].map(o => o.toString(16).padStart(2, '0')).join('');
  const normal = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const dire = (type, titre, texte) => {
    const h = document.createElement('strong'), p = document.createElement('p');
    h.textContent = titre; p.textContent = texte;
    r.className = type; r.replaceChildren(h, p);
  };
  const verifier = async () => {
    const numero = f.numero.value.trim().toUpperCase();
    if (!numero) return;
    let registre;
    try {
      const x = await fetch('data/certificats.json', { cache: 'no-store' });
      if (!x.ok) throw 0;
      registre = await x.json();
    } catch { return dire('non', 'Vérification impossible', 'Le registre n’a pas pu être lu. Contrôlez votre connexion, puis réessayez.'); }
    const c = registre[await empreinte(numero)];
    if (!c) return dire('non', 'Numéro inconnu', 'Aucun certificat ne porte ce numéro. Contrôlez la saisie ou écrivez-nous.');
    if (c.statut === 'exemple') return dire('info', 'Ceci est un exemple', 'Ce numéro figure sur nos modèles. Il n’a été délivré à personne.');
    if (!f.nom.value.trim()) return dire('info', 'Numéro reconnu', 'Saisissez maintenant le nom inscrit sur le certificat.');
    if (c.nom !== await empreinte(`${numero}|${normal(f.nom.value)}`)) return dire('non', 'Le nom ne correspond pas', 'Ce numéro existe, mais pour un autre nom. Contrôlez l’orthographe.');
    if (c.statut === 'annule') return dire('non', 'Certificat annulé', 'Ce certificat a été délivré, puis annulé. Il n’est plus valable.');
    const jour = new Date(`${c.date}T12:00:00`).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }).replace(/^1 /, '1er ');
    dire('oui', 'Certificat authentique', `${MODULES[c.module] ?? c.module} (${c.module}), délivré le ${jour} par AI Endless Bootcamp.`);
  };
  const lire = () => { f.numero.value = decodeURIComponent(location.hash.slice(1)); if (f.numero.value) verifier(); };
  f.addEventListener('submit', e => { e.preventDefault(); verifier(); });
  addEventListener('hashchange', lire);
  lire();
}
