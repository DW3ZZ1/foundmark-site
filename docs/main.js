/* foundmark.be : animations et petites interactions. Le site reste lisible sans ce fichier. */
(() => {
  const racine = document.documentElement;
  const $ = (s, e = document) => e.querySelector(s);
  const $$ = (s, e = document) => [...e.querySelectorAll(s)];
  const borne = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const part = (t, a, b) => borne((t - a) / (b - a));
  const doux = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const sortie = x => 1 - Math.pow(1 - x, 3);
  const garde = {
    lire: (k, ou = sessionStorage) => { try { return ou.getItem(k) || "" } catch { return "" } },
    ecrire: (k, v, ou = sessionStorage) => { try { ou.setItem(k, v) } catch {} }
  };
  const calme = () => racine.classList.contains("calme");

  /* ---------- bouton « animations » en bas de page ---------- */
  const bouton = $(".anim");
  if (bouton) {
    const dire = () => {
      bouton.setAttribute("aria-pressed", String(!calme()));
      bouton.textContent = calme() ? "Animations coupées" : "Animations activées";
    };
    bouton.addEventListener("click", () => {
      racine.classList.toggle("calme");
      garde.ecrire("fm-anim", calme() ? "non" : "", localStorage);
      dire();
      demander();
    });
    dire();
  }

  /* ---------- le nom du visiteur sur l'enseigne ---------- */
  const noms = $$(".nom");
  const enseigne = $("text.nom");
  function nommer(nom) {
    const n = nom.trim() || "Votre entreprise";
    noms.forEach(e => { e.textContent = n });
    if (!enseigne) return;
    enseigne.setAttribute("font-size", 29);
    const place = +enseigne.dataset.max, large = enseigne.getComputedTextLength();
    if (large > place) enseigne.setAttribute("font-size", Math.max(12, 29 * place / large).toFixed(1));
  }
  const peindre = $(".peindre");
  if (peindre) {
    const ouvrir = $("button", peindre), champ = $("input", peindre);
    const basculer = oui => {
      peindre.classList.toggle("ouvert", oui);
      ouvrir.setAttribute("aria-expanded", String(oui));
      if (oui) champ.focus({ preventScroll: true });
    };
    champ.value = garde.lire("fm-nom");
    if (champ.value) document.fonts.ready.then(() => nommer(champ.value));
    ouvrir.addEventListener("click", () => basculer(!peindre.classList.contains("ouvert")));
    champ.addEventListener("input", () => { nommer(champ.value); garde.ecrire("fm-nom", champ.value.trim()) });
    peindre.addEventListener("submit", e => { e.preventDefault(); basculer(false); ouvrir.focus({ preventScroll: true }) });
    peindre.addEventListener("keydown", e => { if (e.key === "Escape") basculer(false) });
    document.addEventListener("pointerdown", e => { if (!peindre.contains(e.target)) basculer(false) });
  }

  /* ---------- la rue : la recherche se tape, le commerce visé s'allume ---------- */
  const scene = $(".scene"), cadre = $(".cadre"), plateau = $(".plateau");
  const tape = $(".tape"), epingle = $(".pin");
  const EPINGLES = { 9: [-75, 150], 1: [155, 118], 2: [445, 200], 3: [710, 134], 4: [940, 176], 5: [1220, 156], 6: [1550, 330], 7: [1845, 128], 8: [2195, 182] };
  const RECHERCHES = [["votre métier à votre ville", 5], ["fleuriste à Namur", 4], ["garage à Arlon", 6], ["comptable à Bruxelles", 7], ["coiffeur à Liège", 3], ["menuisier à Esch", 2]];
  const allumer = (n, oui) => plateau.style.setProperty("--l" + n, oui ? 1 : 0);
  let T = 0;

  function planter(n) {
    epingle.setAttribute("transform", `translate(${EPINGLES[n].join(" ")})`);
    epingle.classList.remove("tombe");
    void epingle.getBoundingClientRect();
    epingle.classList.add("tombe");
  }
  const pause = ms => new Promise(r => setTimeout(r, ms));
  async function chercher() {
    allumer(5, false);
    epingle.style.opacity = 0;
    for (let i = 0; ; i = (i + 1) % RECHERCHES.length) {
      const [texte, n] = RECHERCHES[i];
      const b = $(`.b${n}`, plateau).getBoundingClientRect();
      const visible = b.left > -b.width * .3 && b.right < innerWidth + b.width * .3;
      if (T > .3 || document.hidden || calme()) {
        // le visiteur a quitté le haut de page : on remet la recherche principale et on attend
        tape.textContent = RECHERCHES[0][0];
        allumer(5, true); planter(5); epingle.style.opacity = 1;
        while (T > .05 || document.hidden || calme()) await pause(400);
        continue;
      }
      if (!visible) continue;
      tape.textContent = "";
      for (const c of texte) { tape.textContent += c; await pause(34 + Math.random() * 40); if (T > .3) break }
      if (T > .3) continue;
      await pause(260);
      epingle.style.opacity = 1;
      planter(n);
      await pause(320);
      allumer(n, true);
      await pause(i ? 1900 : 2600);
      if (n !== 5) allumer(n, false);
    }
  }
  if (scene) {
    chercher();
    // passer la souris (ou toucher) allume aussi les commerces
    $$(".bt", plateau).forEach(b => {
      const n = b.dataset.b;
      let t;
      const on = () => { clearTimeout(t); allumer(n, true); if (n !== "5") t = setTimeout(() => allumer(n, false), 2600) };
      b.addEventListener("pointerenter", on);
      b.addEventListener("click", on);
    });
  }

  /* ---------- la scène : tout dépend de T, le nombre d'écrans défilés ---------- */
  const FIN = 4.4;   // la photo d'Au Couillon est en place
  let vh = 1, vw = 1, bureau = true, k = 1, px = 0, py = 0, q0 = null, debut = 0;
  const elt = {};
  function mesurer() {
    vw = racine.clientWidth;
    if (!scene) return;
    vh = cadre.clientHeight;
    bureau = vw >= 900;
    debut = scene.offsetTop;
    // téléphone au repos : centre (px, py) et échelle k
    const x = bureau ? .66 : .5;
    k = bureau ? Math.min(.84 * vh, 740) / 736 : Math.min(vw * .8 / 360, vh * .67 / 620, .92);
    px = vw * x;
    py = bureau ? vh * .53 : vh * .33 + 368 * k;
    const r = elt.requete;
    q0 = { x: r.offsetLeft + r.offsetWidth / 2, y: r.offsetTop + r.offsetHeight / 2, l: r.offsetWidth };
  }
  let photoDemandee = false;
  function peindreScene(t) {
    const monte = doux(part(t, .06, .62)), baisse = doux(part(t, 3.34, 3.72)), zoom = part(t, 3.72, 4.12);
    const tel = monte * (1 - baisse);
    const s = elt;
    // titre
    const part1 = part(t, .04, .34);
    s.ouverture.style.transform = `translateY(${(-part1 * vh * .3).toFixed(1)}px)`;
    s.ouverture.style.opacity = (1 - part(t, .08, .32)).toFixed(3);
    s.ouverture.style.visibility = t > .34 ? "hidden" : "";
    s.peindre.style.opacity = (1 - part(t, .02, .16)).toFixed(3);
    s.peindre.style.visibility = t > .17 ? "hidden" : "";
    // téléphone
    s.telephone.style.visibility = tel > .001 ? "visible" : "hidden";
    const ty = py - vh * .5 + (1 - tel) * vh * 1.25;
    s.telephone.style.transform = `translateY(${ty.toFixed(1)}px) scale(${k.toFixed(4)}) rotate(${((1 - tel) * 7).toFixed(2)}deg)`;
    // la barre de recherche vient se ranger dans le téléphone
    const range = sortie(part(t, .06, .56)), ech = 1 + (308 * k / q0.l - 1) * range;
    const dx = (px - q0.x) * range, dy = (py - 294 * k - q0.y) * range;
    s.requete.style.transform = `translate(${dx.toFixed(1)}px,${dy.toFixed(1)}px) scale(${ech.toFixed(4)})`;
    s.requete.style.visibility = t > .6 ? "hidden" : "";
    s.champ.style.visibility = t > .6 ? "" : "hidden";
    // rue et nuit
    const nuit = monte * (1 - doux(part(t, 3.4, 3.8)));
    s.nuit.style.opacity = (.35 * monte + .65 * nuit).toFixed(3);
    s.voile.style.opacity = (nuit * .5).toFixed(3);
    const z = 1 + zoom * zoom * (bureau ? 3.2 : 4.2);
    plateau.style.transform = `translateX(-56.835%) translateY(${(nuit * (bureau ? 30 : 12)).toFixed(2)}%) scale(${z.toFixed(4)})`;
    s.lueur.style.opacity = (doux(part(t, 3.86, 4.1)) * (1 - doux(part(t, 4.14, FIN)))).toFixed(3);
    s.photo.style.visibility = t > 4.08 ? "visible" : "hidden";
    s.photo.style.opacity = t > 4.08 ? 1 : 0;
    s.ombre.style.opacity = (.12 + .88 * part(t, 4.42, 4.78)).toFixed(3);
    s.photo.style.transform = `scale(${(1.14 - .14 * sortie(part(t, 4.1, 4.7))).toFixed(4)})`;
    cadre.classList.toggle("loin", t > .3);
    cadre.classList.toggle("couvert", t > FIN);
    // étape affichée
    const e = t < .3 ? -1 : t < .72 ? 0 : t < 1.42 ? 1 : t < 2.04 ? 2 : t < 2.74 ? 3 : t < 3.4 ? 4 : 5;
    if (e !== s.e) {
      s.e = e;
      s.etapes.forEach(x => { const n = +x.dataset.e; x.classList.toggle("la", n === e); x.classList.toggle("passe", n < e) });
      s.telephone.dataset.e = borne(e, 1, 4);
      s.note.classList.toggle("la", e > 0 && e < 5);
      s.allo.classList.toggle("la", false);
    }
    s.allo.classList.toggle("la", t > 3.56 && t < 3.86);
    // étape 1 : votre page remonte dans les résultats
    const rang = 4 - 4 * doux(part(t, .82, 1.3)), H = 104;
    s.moi.style.transform = `translateY(${(8 + rang * H).toFixed(1)}px)`;
    s.res.forEach((x, i) => { x.style.transform = `translateY(${(12 + (i + borne(i + 1 - rang)) * H).toFixed(1)}px)` });
    // étape 3 : la réponse s'écrit
    const dits = part(t, 2.14, 2.56) * s.mots.length;
    s.mots.forEach((m, i) => m.classList.toggle("dit", i < dits));
    // étape 4 : le pouce appuie, ça sonne
    s.telephone.classList.toggle("touche", t > 2.98 && t < 3.08);
    s.telephone.classList.toggle("appel-on", t > 3.06);
    if (t > .5 && !photoDemandee) {
      photoDemandee = true;
      const img = $("img", s.photo);
      img.src = bureau ? img.dataset.src : img.dataset.src.replace(".webp", "-tel.webp");
    }
  }
  if (scene) {
    Object.assign(elt, {
      ouverture: $(".ouverture"), peindre, telephone: $(".telephone"), requete: $(".requete"), champ: $(".champ"), nuit: $(".nuit"), voile: $(".voile"),
      lueur: $(".lueur"), photo: $(".photo"), ombre: $(".photo i"), etapes: $$(".etape"), note: $(".note"), allo: $(".allo"), moi: $(".res.moi"), res: $$(".res:not(.moi)"),
      mots: $$(".mot"), e: null
    });
  }

  /* ---------- boucle : suit le défilement avec un peu d'inertie, s'arrête quand rien ne bouge ---------- */
  const haut = $(".haut"), barre = $(".barre-tel");
  let y = scrollY, tourne = false;
  function image() {
    const but = scrollY;
    y = calme() || Math.abs(but - y) > vh * 1.5 ? but : y + (but - y) * (bureau ? .15 : .3);
    if (Math.abs(but - y) < .4) y = but;
    if (scene) { T = (y - debut) / vh; if (T < 7.5) peindreScene(T) }
    haut.classList.toggle("plein", but > (scene ? vh * .3 : 30));
    if (barre) barre.classList.toggle("la", but > (scene ? debut + vh * 4.4 : 320));
    if (y !== but) requestAnimationFrame(image); else tourne = false;
  }
  function demander() { if (!tourne) { tourne = true; requestAnimationFrame(image) } }
  const refaire = () => { mesurer(); demander() };
  addEventListener("scroll", demander, { passive: true });
  addEventListener("resize", refaire);
  mesurer();
  demander();
  document.fonts?.ready.then(refaire);
  addEventListener("load", refaire);

  /* ---------- ce qui apparaît en entrant dans l'écran ---------- */
  const oeil = new IntersectionObserver(l => l.forEach(i => {
    if (i.isIntersecting) { i.target.classList.add("vu"); oeil.unobserve(i.target) }
  }), { rootMargin: "0px 0px -14% 0px", threshold: .12 });
  $$(".monte,.echoppe,.poteau li,.carte,.feuilles").forEach(e => oeil.observe(e));

  /* ---------- la vidéo ne se charge et ne tourne que lorsqu'on la voit ---------- */
  const video = $(".demo video");
  if (video) new IntersectionObserver(l => l.forEach(i => {
    if (i.isIntersecting && !calme()) { video.preload = "auto"; video.play().catch(() => { video.controls = true }) }
    else video.pause();
  }), { threshold: .25 }).observe(video);
  if (video && calme()) video.controls = true;

  /* ---------- carte des zones : survoler un nom éclaire la zone ---------- */
  const carte = $(".carte");
  $$(".zones-liens a").forEach(a => {
    const on = () => { carte.dataset.z = a.dataset.z }, off = () => { delete carte.dataset.z };
    a.addEventListener("pointerenter", on); a.addEventListener("focus", on);
    a.addEventListener("pointerleave", off); a.addEventListener("blur", off);
  });

  /* ---------- mini-audit : l'email s'écrit pendant qu'on remplit ---------- */
  const form = $(".demande-form");
  if (form) {
    const lettre = $("[data-lettre]"), etat = $("[data-etat]"), v = n => form.elements[n].value.trim();
    const texte = () => {
      const nom = garde.lire("fm-nom");
      return `Bonjour,\n\nJe souhaite recevoir un mini-audit gratuit${nom ? ` pour ${nom}` : ""}.\n\nSite internet : ${v("site")}\nMétier : ${v("metier")}\nVille ou zone : ${v("ville")}\nTéléphone (facultatif) : ${v("tel")}\n\nMerci,\n`;
    };
    const ecrire = () => { lettre.textContent = texte().trimEnd() };
    form.addEventListener("input", ecrire);
    form.addEventListener("submit", e => {
      e.preventDefault();
      location.href = `mailto:${form.dataset.mail}?subject=${encodeURIComponent("Mini-audit gratuit")}&body=${encodeURIComponent(texte())}`;
      etat.textContent = `Votre messagerie s’ouvre avec l’email prêt. Rien ne se passe ? Copiez le texte et envoyez-le à ${form.dataset.mail}.`;
    });
    $("[data-copier]").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(texte());
        etat.textContent = `Texte copié. Collez-le dans un email à ${form.dataset.mail}.`;
      } catch {
        getSelection().selectAllChildren(lettre);
        etat.textContent = `Le texte est sélectionné : copiez-le et envoyez-le à ${form.dataset.mail}.`;
      }
    });
    ecrire();
  }
})();
