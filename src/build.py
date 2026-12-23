#!/usr/bin/env python3
"""Génère le site statique foundmark.be dans ../docs à partir des gabarits ci-dessous."""
import hashlib, html, json, pathlib, re, shutil, subprocess
from urllib.parse import quote

import dessins
import rue

SRC = pathlib.Path(__file__).parent
OUT = SRC.parent / "docs"
BASE = "https://foundmark.be"
TODAY = "2026-12-22"
ARTICLES_DATE = "2026-12-15"
EMAIL = "contact@foundmark.be"
TEL_HREF = "+32478034514"
TEL = "+32 478 03 45 14"
LINKEDIN = "https://www.linkedin.com/in/louis-van-holm-/"
# change avec le style et le script : un visiteur déjà venu ne garde pas les anciens fichiers en mémoire
VERSION = hashlib.md5(b"".join((SRC / f).read_bytes() for f in ("rue.css", "style.css", "main.js"))).hexdigest()[:8]

ORG = {
    "@type": "ProfessionalService",
    "@id": f"{BASE}/#org",
    "name": "Foundmark",
    "url": f"{BASE}/",
    "logo": f"{BASE}/favicon.svg",
    "image": f"{BASE}/og.png",
    "email": EMAIL,
    "telephone": TEL_HREF,
    "description": "Référencement Google et IA (SEO + GEO) pour PME : contenus, fiche Google, corrections du site et mesure mensuelle.",
    "founder": {"@type": "Person", "@id": f"{BASE}/#louis", "name": "Louis Van Holm", "sameAs": [LINKEDIN]},
    "sameAs": [LINKEDIN],
    "areaServed": [
        {"@type": "AdministrativeArea", "name": "Wallonie"},
        {"@type": "AdministrativeArea", "name": "Région de Bruxelles-Capitale"},
        {"@type": "Country", "name": "Luxembourg"},
    ],
    "availableLanguage": "fr",
    "priceRange": "190 € à 390 € HTVA par mois",
    "knowsAbout": ["Référencement naturel (SEO)", "Référencement local", "Generative Engine Optimization (GEO)",
                   "Fiche Google Business Profile", "Rédaction web"],
}

ARTICLES = [
    {
        "slug": "toiture-wallonie-renopack-2027",
        "sector": "Couvreur, Wallonie",
        "for": "une entreprise de toiture en Wallonie",
        "short": "Rénover sa toiture en Wallonie en 2027 : la fin des primes",
        "seo": "Toiture en Wallonie 2027 : Rénopack, Rénoprêt, fin des primes",
        "query": "prime toiture wallonie 2027",
        "teaser": "Depuis le 1er octobre 2026, les primes à la rénovation poste par poste ont pris fin. Rénopack, Rénoprêt, audit logement, TVA à 6 % : ce qui change pour refaire un toit.",
    },
    {
        "slug": "vendre-bruxelles-documents",
        "src": "immobilier-bxl-vendre-documents",
        "sector": "Agence immobilière, Bruxelles",
        "for": "une agence immobilière bruxelloise",
        "short": "Vendre à Bruxelles : les documents à préparer",
        "seo": "Vendre à Bruxelles en 2027 : les documents à préparer",
        "query": "documents vente maison bruxelles",
        "teaser": "PEB, attestation du sol, contrôle électrique, urbanisme, copropriété : la check-list du vendeur, et l'abattement qui intéresse l'acheteur.",
    },
    {
        "slug": "klimabonus-luxembourg-isolation-fenetres",
        "src": "renovation-menuiserie-lu-klimabonus",
        "sector": "Menuiserie et rénovation, Luxembourg",
        "for": "une entreprise de menuiserie et de rénovation au Luxembourg",
        "short": "Klimabonus 2026-2030 : ce que l'État rembourse",
        "seo": "Klimabonus 2026 : isolation et fenêtres au Luxembourg",
        "query": "klimabonus fenêtres luxembourg",
        "teaser": "Montants par m², conditions techniques, accord de principe avant travaux et, dès 2027, l'aide déduite de la facture.",
    },
]

CONSEILS_DATE = "2026-12-23"
CONSEILS_VERIFIE = "23 décembre 2026"
CONSEILS = [
    {
        "slug": "entreprise-absente-google-maps",
        "sector": "Fiche Google",
        "short": "Entreprise absente de Google Maps",
        "seo": "Mon entreprise n'apparaît pas sur Google Maps : que faire ?",
        "teaser": "Un test de deux minutes pour savoir si votre fiche est bloquée ou seulement mal classée, et quoi corriger dans chaque cas.",
    },
    {
        "slug": "fiche-google-sans-adresse",
        "sector": "Fiche Google",
        "short": "Fiche Google sans adresse",
        "seo": "Fiche Google sans adresse : le guide des indépendants",
        "teaser": "Vous travaillez chez vos clients ? Vous pouvez masquer votre adresse privée. Les étapes, le choix des communes et la vidéo de validation.",
    },
    {
        "slug": "combien-de-temps-referencement-google",
        "sector": "Référencement",
        "short": "Combien de temps pour être référencé",
        "seo": "Combien de temps pour être référencé sur Google ?",
        "teaser": "Les délais annoncés par Google, ce qu'une grande étude a mesuré, et comment voir si votre site progresse avant l'arrivée des premiers clients.",
    },
]

POLICE_PRELOAD = '<link rel="preload" href="/fonts/overpass.woff2" as="font" type="font/woff2" crossorigin>'


def esc(s):
    return html.escape(s, quote=True)


def head(title, desc, path, jsonld, og_type="website", corps="page"):
    url = BASE + path
    ld = json.dumps({"@context": "https://schema.org", "@graph": jsonld}, ensure_ascii=False, indent=1)
    return f"""<!doctype html>
<html lang="fr-BE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Foundmark">
<meta property="og:locale" content="fr_BE">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0a1a30">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{POLICE_PRELOAD}
<link rel="stylesheet" href="/style.css?v={VERSION}">
<script>document.documentElement.classList.add("js");try{{if(localStorage.getItem("fm-anim")==="non")document.documentElement.classList.add("calme")}}catch(e){{}}</script>
<script src="/main.js?v={VERSION}" defer></script>
<script type="application/ld+json">
{ld}
</script>
</head>
<body class="{corps}">
<a class="passer" href="#contenu">Aller au contenu</a>
"""


NAV = f"""<header class="haut">
  <a class="logo" href="/"><img src="/logo.svg" alt="Foundmark, accueil" width="136" height="32"></a>
  <nav aria-label="Navigation principale">
    <a class="court" href="/#offre">Tarifs</a>
    <a class="court" href="/exemples/">Exemples</a>
    <a href="/#faq">Questions</a>
    <a class="nav-tel" href="tel:{TEL_HREF}">{TEL}</a>
    <a class="bouton petit" href="/mini-audit/">Mini-audit gratuit</a>
  </nav>
</header>
"""

FOOTER = f"""<footer class="pied">
  <div class="in">
    <div class="pied-marque">
      <img src="/logo.svg" alt="Foundmark" width="136" height="32" loading="lazy">
      <p>Référencement Google et IA pour les PME de Wallonie, de Bruxelles et du Luxembourg. Fondé par Louis Van Holm.</p>
    </div>
    <div>
      <h2>Pages</h2>
      <ul>
        <li><a href="/#offre">Offre et tarifs</a></li>
        <li><a href="/exemples/">Exemples d'articles</a></li>
        <li><a href="/conseils/">Conseils</a></li>
        <li><a href="/mini-audit/">Mini-audit gratuit</a></li>
      </ul>
    </div>
    <div>
      <h2>Zones</h2>
      <ul>
        <li><a href="/referencement-liege/">Référencement à Liège</a></li>
        <li><a href="/referencement-wallonie/">Référencement en Wallonie</a></li>
        <li><a href="/referencement-bruxelles/">Référencement à Bruxelles</a></li>
        <li><a href="/referencement-luxembourg/">Référencement au Luxembourg</a></li>
      </ul>
    </div>
    <div>
      <h2>Contact</h2>
      <ul>
        <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li><a href="tel:{TEL_HREF}">{TEL}</a></li>
        <li><a href="{LINKEDIN}" rel="me noopener">Louis Van Holm sur LinkedIn</a></li>
        <li>© 2026 Foundmark</li>
      </ul>
    </div>
    <p class="pied-anim"><button type="button" class="anim" aria-pressed="true">Animations activées</button></p>
  </div>
</footer>
<div class="barre-tel"><a class="bouton trait" href="tel:{TEL_HREF}">Appeler</a><a class="bouton" href="/mini-audit/">Mini-audit gratuit</a></div>
</body>
</html>
"""


def entete_page(titre, chapo="", fil=None, apres="", accroche=""):
    """Haut des pages intérieures : la même rue, en bandeau."""
    miettes = ""
    if fil:
        miettes = '<ol class="fil">' + "".join(
            f'<li><a href="{p}">{esc(n)}</a></li>' if p else f'<li aria-current="page">{esc(n)}</li>' for n, p in fil) + "</ol>"
    return NAV + f"""<section class="tete">
  <img class="tete-rue" src="/rue.svg" alt="" width="3800" height="760">
  <div class="in">
    {miettes}
    {f'<p class="metier">{accroche}</p>' if accroche else ''}
    <h1>{re.sub(r"(mini-audit|[0-9]{4}-[0-9]{4})", r'<span class="nb">\1</span>', titre)}</h1>
    {f'<p class="chapo">{chapo}</p>' if chapo else ''}
    {apres}
  </div>
</section>
"""


def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + p} for i, (n, p) in enumerate(items)]}


def typo(s):
    """Typographie française hors balises : espaces insécables avant : ? ! ; et apostrophes courbes."""
    def texte(m):
        t = m.group(1) if m.group(1).startswith("><") else m.group(1).replace("&#x27;", "'")
        t = re.sub(r" ([:?!;»€%])", "\u00a0\\1", t).replace("« ", "«\u00a0")
        return re.sub(r"(?<=[A-Za-zÀ-ÿ])'(?=[A-Za-zÀ-ÿ])", "’", t)
    return re.sub(r"(>[^<]*)", texte, s)


def write(path, content):
    f = OUT / path.lstrip("/")
    if path.endswith("/"):
        f = f / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(typo(content))


# ---------- Articles ----------
def parse_article(a):
    md = (SRC / f"{a.get('src', a['slug'])}.md").read_text()
    md = re.split(r"\n---\s*\n\s*### Notes pour Louis", md)[0]
    title = re.search(r"^# (.+)$", md, re.M).group(1).strip()
    meta = re.search(r"Méta-description proposée[^:]*:\*\*\s*(.+)", md).group(1).strip()
    md = re.sub(r"^# .+\n", "", md, count=1, flags=re.M)
    md = re.sub(r"^\*Article d'exemple[^\n]*\*\n", "", md, flags=re.M)
    md = re.sub(r"^> \*\*Méta-description[^\n]*\n", "", md, flags=re.M)
    md = re.sub(r"^\*\[Appel à l.action[^\n]*\]\*\n", "", md, flags=re.M)
    body, _, sources = md.partition("### Sources")
    body = re.sub(r"^---\s*$", "", body, flags=re.M)
    sources = "### Sources" + sources
    sources = re.sub(r"^---\s*$", "", sources, flags=re.M)
    conv = lambda t: subprocess.run(["pandoc", "-f", "markdown-auto_identifiers+autolink_bare_uris", "-t", "html5", "--wrap=none"], input=t,
                                     capture_output=True, text=True, check=True).stdout
    bh = conv(body)
    bh = re.sub(r"<table>", '<div class="tbl"><table>', bh).replace("</table>", "</table></div>")
    bh = re.sub(r'<colgroup>.*?</colgroup>', "", bh, flags=re.S)
    sh = conv(sources).replace("<h3", "<h2").replace("</h3>", "</h2>")
    # liens en clair -> liens cliquables courts
    sh = re.sub(r'<a href="([^"]+)"[^>]*>[^<]+</a>',
                lambda m: f'<a href="{m.group(1)}" rel="noopener">{m.group(1).split("/")[2].removeprefix("www.")}</a>', sh)
    words = len(re.sub(r"<[^>]+>", " ", bh).split())
    return title, meta, bh, sh, words


def article_page(a):
    title, meta, bh, sh, words = parse_article(a)
    a["title"] = title
    path = f"/exemples/{a['slug']}/"
    ld = [ORG, {"@type": "Article", "@id": BASE + path + "#article", "headline": title, "description": meta,
                "inLanguage": "fr", "datePublished": ARTICLES_DATE, "dateModified": ARTICLES_DATE, "wordCount": words,
                "author": {"@type": "Person", "@id": f"{BASE}/#louis", "name": "Louis Van Holm", "worksFor": {"@id": f"{BASE}/#org"}},
                "publisher": {"@id": f"{BASE}/#org"}, "mainEntityOfPage": BASE + path, "image": f"{BASE}/og.png"},
          crumbs_ld([("Accueil", "/"), ("Exemples d'articles", "/exemples/"), (a["short"], path)])]
    page = head(f"{a['seo']} | Foundmark", meta, path, ld, "article", "page article-page") + entete_page(
        esc(title), fil=[("Accueil", "/"), ("Exemples d'articles", "/exemples/"), (a["sector"], None)],
        apres=f'<p class="signature">Par Louis Van Holm, Foundmark. Informations vérifiées le 3 décembre 2026. Environ {round(words, -2):,} mots.</p>') + f"""<main id="contenu">
  <div class="in">
    <article class="article">
      <p class="encadre"><strong>Exemple de travail.</strong> J'ai rédigé cet article pour montrer ce que j'écris pour {esc(a['for'])}. Il n'a été publié chez aucun client. Recherche Google visée : <strong>{esc(a['query'])}</strong>. Il s'agit d'une information générale, à jour à la date indiquée : vérifiez votre situation auprès des sources officielles citées en bas de page.</p>
{bh}
      <div class="sources">
{sh}
      </div>
    </article>
    <div class="suite">
      <h2>Le même travail pour votre entreprise ?</h2>
      <p>Envoyez l'adresse de votre site : je vous dis gratuitement où vous apparaissez sur Google et dans ChatGPT pour votre métier et votre ville, et quels sujets vous feraient gagner des visites.</p>
      <p class="actions"><a class="bouton" href="/mini-audit/">Demander mon mini-audit gratuit</a></p>
    </div>
  </div>
</main>
""" + FOOTER
    write(path, page)


# ---------- Liste des exemples ----------
def feuilles(niveau="h3", longues=False, articles=ARTICLES, dossier="exemples"):
    """Les articles, présentés comme des feuilles imprimées."""
    out = []
    for i, a in enumerate(articles, 1):
        out.append(f"""      <a class="feuille n{i}" href="/{dossier}/{a['slug']}/">
        <span class="rubrique">{esc(a['sector'])}</span>
        <{niveau}>{esc(a['title'])}</{niveau}>
        <p>{esc(a['teaser'])}</p>
        {f'<p class="visee">Recherche visée : <b>{esc(a["query"])}</b></p>' if longues else ''}
        <span class="lire">Lire l'article</span>
      </a>""")
    return "\n".join(out)


def examples_page():
    path = "/exemples/"
    desc = "Trois articles d'exemple rédigés par Foundmark pour des PME : toiture en Wallonie, agence immobilière à Bruxelles, rénovation au Luxembourg."
    ld = [ORG, {"@type": "CollectionPage", "@id": BASE + path, "name": "Exemples d'articles", "description": desc,
                "isPartOf": {"@id": f"{BASE}/#site"},
                "hasPart": [{"@id": f"{BASE}/exemples/{a['slug']}/#article"} for a in ARTICLES]},
          crumbs_ld([("Accueil", "/"), ("Exemples d'articles", path)])]
    page = head("Exemples d'articles pour PME | Foundmark", desc, path, ld) + entete_page(
        "Ce que vous recevriez.",
        "Trois articles écrits pour montrer le ton et la méthode, un par type d'entreprise. Chacun vise une recherche précise que tapent vos clients, y répond avec des sources officielles et se termine par un contact vers l'entreprise.",
        fil=[("Accueil", "/"), ("Exemples d'articles", None)]) + f"""<main id="contenu">
  <section class="exemples">
    <div class="in">
      <div class="feuilles">
{feuilles("h2", True)}
      </div>
      <p class="petit">Ces articles n'ont été publiés chez aucun client. Ils sont à jour au 3 décembre 2026 ; les règles qu'ils décrivent peuvent évoluer.</p>
      <p class="actions"><a class="bouton" href="/mini-audit/">Recevoir mon mini-audit gratuit</a></p>
    </div>
  </section>
</main>
""" + FOOTER
    write(path, page)


# ---------- Conseils ----------
def conseil_page(a):
    title, meta, bh, sh, words = parse_article(a)
    a["title"] = title
    path = f"/conseils/{a['slug']}/"
    ld = [ORG, {"@type": "Article", "@id": BASE + path + "#article", "headline": title, "description": meta,
                "inLanguage": "fr", "datePublished": CONSEILS_DATE, "dateModified": CONSEILS_DATE, "wordCount": words,
                "author": {"@type": "Person", "@id": f"{BASE}/#louis", "name": "Louis Van Holm", "worksFor": {"@id": f"{BASE}/#org"}},
                "publisher": {"@id": f"{BASE}/#org"}, "mainEntityOfPage": BASE + path, "image": f"{BASE}/og.png"},
          crumbs_ld([("Accueil", "/"), ("Conseils", "/conseils/"), (a["short"], path)])]
    autres = ", ".join(f'<a href="/conseils/{o["slug"]}/">{esc(o["short"])}</a>' for o in CONSEILS if o is not a)
    page = head(f"{a['seo']} | Foundmark", meta, path, ld, "article", "page article-page") + entete_page(
        esc(title), fil=[("Accueil", "/"), ("Conseils", "/conseils/"), (a["short"], None)],
        apres=f'<p class="signature">Par Louis Van Holm, Foundmark. Informations vérifiées le {CONSEILS_VERIFIE}.</p>') + f"""<main id="contenu">
  <div class="in">
    <article class="article">
{bh}
      <div class="sources">
{sh}
      </div>
    </article>
    <div class="suite">
      <h2>Vous préférez que je regarde pour vous ?</h2>
      <p>Envoyez-moi le nom de votre entreprise et votre commune. Je vérifie gratuitement où vous apparaissez sur Google et dans Maps, et je vous dis quoi corriger d'abord.</p>
      <p class="actions"><a class="bouton" href="/mini-audit/">Demander mon mini-audit gratuit</a></p>
      <p class="petit">À lire aussi : {autres}.</p>
    </div>
  </div>
</main>
""" + FOOTER
    write(path, page)


def conseils_page():
    path = "/conseils/"
    desc = "Fiche Google, Google Maps, délais de référencement : des réponses claires aux questions des indépendants et des PME, avec les sources officielles."
    ld = [ORG, {"@type": "CollectionPage", "@id": BASE + path, "name": "Conseils", "description": desc,
                "isPartOf": {"@id": f"{BASE}/#site"},
                "hasPart": [{"@id": f"{BASE}/conseils/{a['slug']}/#article"} for a in CONSEILS]},
          crumbs_ld([("Accueil", "/"), ("Conseils", path)])]
    page = head("Conseils Google pour indépendants et PME | Foundmark", desc, path, ld) + entete_page(
        "Vos questions sur Google.",
        "Je réponds ici aux questions que se posent les indépendants et les PME. Vous pouvez tout faire vous-même.",
        fil=[("Accueil", "/"), ("Conseils", None)]) + f"""<main id="contenu">
  <section class="exemples">
    <div class="in">
      <div class="feuilles">
{feuilles("h2", articles=CONSEILS, dossier="conseils")}
      </div>
      <p class="petit">Chaque page cite ses sources officielles et la date de vérification. Une question manque ? Écrivez-moi à {EMAIL}.</p>
      <p class="actions"><a class="bouton" href="/mini-audit/">Recevoir mon mini-audit gratuit</a></p>
    </div>
  </section>
</main>
""" + FOOTER
    write(path, page)


# ---------- Mini-audit ----------
def audit_page():
    path = "/mini-audit/"
    desc = "Mini-audit gratuit : où votre entreprise apparaît sur Google et dans ChatGPT pour votre métier et votre ville, qui passe devant vous et ce qui vous freine."
    body = "Bonjour,\n\nJe souhaite recevoir un mini-audit gratuit.\n\nSite internet : \nMétier : \nVille ou zone : \nTéléphone (facultatif) : \n\nMerci,\n"
    mailto = f"mailto:{EMAIL}?subject={quote('Mini-audit gratuit')}&body={quote(body)}"
    ld = [ORG, {"@type": "Service", "@id": BASE + path + "#service", "name": "Mini-audit gratuit Google + IA",
                "provider": {"@id": f"{BASE}/#org"}, "description": desc, "areaServed": ORG["areaServed"],
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}},
          crumbs_ld([("Accueil", "/"), ("Mini-audit gratuit", path)])]
    page = head("Mini-audit gratuit Google et IA | Foundmark", desc, path, ld, corps="page audit-page") + entete_page(
        "Votre mini-audit gratuit, sur Google et les IA.",
        "Envoyez votre site, votre métier et votre ville. Je vous réponds moi-même avec ce qui ne va pas et ce qui peut se corriger vite.",
        fil=[("Accueil", "/"), ("Mini-audit gratuit", None)]) + f"""<main id="contenu">
  <section class="demande">
    <div class="in">
      <div class="carte-demande">
        <form class="demande-form" data-mail="{EMAIL}" action="{esc(mailto)}" method="get">
          <h2>Remplissez, l'email s'écrit tout seul.</h2>
          <p><label for="d-site">Votre site internet</label><input id="d-site" name="site" type="text" inputmode="url" autocomplete="url" placeholder="Site web ou page Facebook"></p>
          <p><label for="d-metier">Votre métier</label><input id="d-metier" name="metier" type="text" placeholder="Menuisier, comptable, fleuriste…"></p>
          <p><label for="d-ville">Votre ville ou votre zone</label><input id="d-ville" name="ville" type="text" placeholder="Namur, Uccle, Esch-sur-Alzette…"></p>
          <p><label for="d-tel">Votre téléphone (facultatif)</label><input id="d-tel" name="tel" type="tel" autocomplete="tel" placeholder="Si vous préférez que j'appelle"></p>
          <p class="actions"><button class="bouton" type="submit">Ouvrir mon email</button><button class="bouton trait" type="button" data-copier>Copier le texte</button></p>
          <p class="petit" role="status" data-etat></p>
        </form>
        <div class="demande-lettre">
          <p>À : <a href="{esc(mailto)}"><strong>{EMAIL}</strong></a></p>
          <pre data-lettre>Bonjour,

Je souhaite recevoir un mini-audit gratuit.

Site internet :
Métier :
Ville ou zone :
Téléphone (facultatif) :

Merci,</pre>
          <p>Vous préférez en parler ? Appelez-moi au <a href="tel:{TEL_HREF}"><strong>{TEL}</strong></a>.</p>
          <p class="petit">Rien n'est enregistré sur ce site : l'email part de votre messagerie. Vos coordonnées servent uniquement à vous répondre. Elles ne sont ni revendues ni ajoutées à une liste d'envoi.</p>
        </div>
      </div>
    </div>
  </section>
  <section class="recevez">
    <div class="in">
      <h2 class="monte">Ce que vous recevez.</h2>
      <dl class="reponses">
        <div><dt>Où vous apparaissez sur Google</dt><dd>Votre position sur les recherches « métier + ville » que tapent vos clients, avec votre site et dans Google Maps.</dd></div>
        <div><dt>Si les IA vous citent</dt><dd>Quelques questions de vos clients posées à ChatGPT et aux autres assistants : êtes-vous cité, et qui l'est à votre place ?</dd></div>
        <div><dt>Qui passe devant vous</dt><dd>Les concurrents les mieux placés, et ce qu'ils ont que votre site n'a pas encore.</dd></div>
        <div><dt>Ce qui vous freine</dt><dd>Les points de votre site et de votre fiche Google qui pèsent sur votre visibilité, en commençant par ceux qui se corrigent vite.</dd></div>
      </dl>
    </div>
  </section>
  <section class="ensuite">
    <div class="in">
      <h2 class="monte">Et ensuite ? Rien d'obligatoire.</h2>
      <p class="chapo">Le mini-audit est à vous. Pour aller plus loin, l'audit complet coûte 290 € HTVA, déduits du 1er mois si vous prenez un suivi.</p>
      <p class="actions"><a class="bouton" href="/#offre">Voir les formules</a></p>
    </div>
  </section>
</main>
""" + FOOTER
    write(path, page)


# ---------- Accueil ----------
FAQ = [
    ("Qu'est-ce que le GEO ?",
     "C'est le référencement dans les assistants IA (ChatGPT, Perplexity, Gemini, aperçus IA de Google). Il repose sur des pages qui répondent clairement aux questions de vos clients, des données structurées, et des informations cohérentes sur votre fiche Google et dans les annuaires que ces outils lisent."),
    ("Combien coûte un accompagnement Foundmark ?",
     "Mini-audit : gratuit. Audit Google + IA : 290 € HTVA une fois, déduit du premier mois si vous continuez. Suivi : 190 € HTVA/mois (Essentiel) ou 390 € HTVA/mois (Complet), sans engagement, préavis d'un mois."),
    ("Garantissez-vous la première place sur Google ou une citation par ChatGPT ?",
     "Non, personne ne contrôle ces résultats. Je m'engage sur des livrables datés et une mesure chaque mois, sur les mêmes recherches et les mêmes questions."),
    ("Que contient le mini-audit gratuit ?",
     "Votre position sur Google et Maps pour votre métier et votre ville, quelques questions testées sur les IA, les concurrents devant vous et ce qui vous freine. Envoyez simplement l'adresse de votre site à contact@foundmark.be."),
]


def order_link(formule):
    body = f"Bonjour Louis,\n\nLa formule {formule} m'intéresse.\n\nSite internet : \nMétier : \nVille : \nTéléphone : \n\nMerci,\n"
    return f"mailto:{EMAIL}?subject={quote('Foundmark : ' + formule)}&body={quote(body)}"


NOM = '<span class="nom">Votre entreprise</span>'
LOUPE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>'


def ecrans():
    """Les quatre écrans du téléphone. Purement décoratif : le texte utile est dans .etapes."""
    autres = [("Un annuaire", "Les 10 meilleurs pros de votre ville"), ("Un concurrent", "Votre métier, dans votre ville"),
              ("Un comparateur", "Recevez 3 devis en 2 minutes"), ("Un autre concurrent", "Contactez-nous")]
    lignes = "".join(f'<div class="res r{i}"><b>{n}</b><strong>{t}</strong><i></i><i></i></div>' for i, (n, t) in enumerate(autres))
    reponse = "Oui, il y en a plusieurs. @ explique clairement ce qu'elle fait, ses prix et sa zone. Ses clients en parlent bien.".split(" ")
    mots = " ".join(f'<span class="mot">{NOM}</span>' if m == "@" else f'<span class="mot">{m}</span>' for m in reponse)
    return f"""<div class="ecran">
        <div class="etat"><span>18:42</span><svg viewBox="0 0 58 14"><path d="M0 14v-4h3v4zM5 14V7h3v7zM10 14V4h3v10zM15 14V0h3v14z"/><rect x="31" y="1.5" width="22" height="11" rx="3" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="33.5" y="4" width="13" height="6" rx="1.2"/><path d="M55 5v4q2-.6 2-2t-2-2z"/></svg></div>
        <div class="champ">{LOUPE}<span>votre métier à votre ville</span></div>
        <div class="vue v1"><p class="onglets"><b>Tout</b><span>Plans</span><span>Images</span><span>Avis</span></p>
          <div class="liste">{lignes}<div class="res moi"><b>{NOM}</b><strong>Votre métier à votre ville</strong><em>Services, prix, délais et photos de vos réalisations.</em></div></div></div>
        <div class="vue v2">{dessins.quartier()}{dessins.goutte("g1")}{dessins.goutte("g2")}{dessins.goutte("g3")}{dessins.goutte("moi")}
          <div class="fiche"><svg class="soir" viewBox="1066 400 308 244" preserveAspectRatio="xMidYMid slice"><use href="#b5"/></svg><div><b>{NOM}</b><span class="ouvert">Ouvert</span><p><i>Appeler</i><i>Itinéraire</i></p></div></div></div>
        <div class="vue v3"><p class="ia">Assistant IA</p><p class="moi-dit">Tu connais quelqu'un de bien pour ça, près de chez moi&nbsp;?</p><p class="ia-dit">{mots}</p><p class="puces"><span>votre site</span><span>votre fiche Google</span></p><p class="saisie">Poser une question</p></div>
        <div class="vue v4"><svg class="devanture soir" viewBox="1060 150 320 494" preserveAspectRatio="xMidYMax slice"><use href="#b5"/></svg>
          <div class="fiche-site"><b>{NOM}</b><p>Votre métier à votre ville</p><span class="appeler">Appeler</span><i></i><i></i></div>
          <div class="appel"><span class="rond">{dessins.goutte("moi")}</span><b>{NOM}</b><p>Appel en cours <span class="chrono">00:01</span></p><span class="raccrocher"></span></div></div>
      </div>"""


ETAPES = [
    ("Il tape son besoin sur Google.", "J'écris les pages qui répondent à ce qu'il cherche, avec votre métier et votre ville."),
    ("Il regarde le plan.", "Je complète votre fiche Google et je réponds aux avis que vous recevez."),
    ("Il demande à ChatGPT.", "Chaque mois, je pose les questions de vos clients aux IA. Vous voyez si elles vous citent, et ce qui manque pour que ça arrive."),
    ("Il ouvre votre site, et il appelle.", "Je corrige ce qui le ferait repartir, comme une page trop lente ou un numéro introuvable."),
]

FORMULES = [
    ("Audit Google + IA", "290 €", "HTVA, une fois", [
        "Vos positions et les recherches faciles à gagner",
        "Votre fiche Google face aux 3 premiers",
        "20 questions de vos clients testées sur ChatGPT, Perplexity et Gemini",
        "Un plan d'actions classé par impact, et 30 minutes au téléphone"],
     "Livré en 5 jours ouvrés. Déduit du 1er mois si vous continuez.", "Commander l'audit"),
    ("Essentiel", "190 €", "HTVA par mois", [
        "1 page ou article par mois",
        "Fiche Google : 4 publications, avis répondus sous 48 h",
        "Test sur les IA : 10 questions",
        "Rapport d'une page"],
     "Pour démarrer sans gros budget.", "Choisir Essentiel"),
    ("Complet", "390 €", "HTVA par mois", [
        "2 pages ou articles par mois",
        "Corrections du site chaque mois",
        "Fiche Google suivie, annuaires mis en cohérence",
        "Test sur les IA : 20 questions, et suivi des positions",
        "Rapport et appel de 15 minutes chaque mois"],
     "Pour gagner des places dans votre ville.", "Choisir Complet"),
]

METHODE = [("On s'appelle", "30 minutes sur votre métier."), ("Je propose les sujets", "Vous dites oui ou non."),
           ("Vous relisez", "Vous gardez le dernier mot."), ("On mesure", "Rapport d'une page.")]


def home_page():
    path = "/"
    desc = "Foundmark aide les PME de Wallonie, de Bruxelles et du Luxembourg à être trouvées sur Google et citées par les IA. Mini-audit gratuit, suivi dès 190 € HTVA."
    offers = [("Audit Google + IA", "290", "Paiement unique, déduit du premier mois si vous continuez"),
              ("Essentiel", "190", "Par mois, sans engagement"),
              ("Complet", "390", "Par mois, sans engagement")]
    org = dict(ORG)
    org["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": "Formules Foundmark", "itemListElement": [
        {"@type": "Offer", "name": n, "description": d, "price": p, "priceCurrency": "EUR",
         "priceSpecification": {"@type": "PriceSpecification", "price": p, "priceCurrency": "EUR", "valueAddedTaxIncluded": False}}
        for n, p, d in offers]}
    ld = [org,
          {"@type": "WebSite", "@id": f"{BASE}/#site", "url": f"{BASE}/", "name": "Foundmark", "inLanguage": "fr",
           "publisher": {"@id": f"{BASE}/#org"}},
          {"@type": "Person", "@id": f"{BASE}/#louis", "name": "Louis Van Holm", "jobTitle": "Fondateur", "image": f"{BASE}/img/louis.jpg",
           "worksFor": {"@id": f"{BASE}/#org"}, "sameAs": [LINKEDIN]},
          {"@type": "FAQPage", "@id": f"{BASE}/#faq", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in FAQ]}]
    faq_html = "\n".join(f"<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>" for q, r in FAQ)
    etapes = "\n".join(f'      <div class="etape" data-e="{i}"><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for i, (t, d) in enumerate(ETAPES, 1))
    echoppes = "\n".join(f"""      <article class="echoppe c{i}">
        <h3>{esc(n)}</h3>
        <div class="toile" aria-hidden="true"></div>
        <div class="vitre">
          <p class="prix"><strong>{esc(p)}</strong> <span>{esc(u)}</span></p>
          <ul>{"".join(f"<li>{esc(x)}</li>" for x in li)}</ul>
          <p class="fin">{esc(note)}</p>
          <a class="bouton encre" href="{esc(order_link(n))}">{esc(b)}</a>
          <div class="volet" aria-hidden="true"></div>
        </div>
      </article>""" for i, (n, p, u, li, note, b) in enumerate(FORMULES, 1))
    methode = "\n".join(f"        <li><h3>{esc(t)}</h3><p>{esc(d)}</p></li>" for t, d in METHODE)
    page = head("Référencement Google et IA pour PME à Liège et Bruxelles | Foundmark", desc, path, ld, corps="accueil") + NAV + f"""<main id="contenu">
<section class="scene" id="haut" aria-labelledby="titre">
  <div class="cadre">
    <div class="ciel" aria-hidden="true"><i class="nuit"></i><i class="etoiles"></i>{rue.nuages()}</div>
    <div class="plateau" aria-hidden="true"><svg class="rue soir" viewBox="-360 0 2780 760"><g id="horizon" class="rue">{rue.horizon()}</g><g class="rallonge"><use href="#rue" x="-2980"/><use href="#rue" x="2980"/></g>{rue.rue(ids=True)}{rue.epingle()}</svg></div>
    <i class="voile" aria-hidden="true"></i>
    <div class="ouverture">
      <p class="metier">Référencement Google et IA pour les PME de Wallonie, de Bruxelles et du Luxembourg.</p>
      <h1 id="titre">Vos clients vous&nbsp;cherchent. <span>Qu'ils vous trouvent.</span></h1>
      <p class="chapo">Sur Google et sur ChatGPT, ils&nbsp;tombent souvent sur vos concurrents.</p>
      <p class="actions"><a class="bouton" href="/mini-audit/">Mon mini-audit gratuit</a><a class="bouton trait" href="tel:{TEL_HREF}">Appeler<span class="large">Louis</span></a></p>
    </div>
    <div class="requete" aria-hidden="true">{LOUPE}<span class="tape">votre métier à votre ville</span><i></i></div>
    <form class="peindre" autocomplete="off"><button type="button" aria-expanded="false" aria-controls="peindre-champ">Mettez votre nom</button><span id="peindre-champ"><label for="nom-pro">Le nom de votre entreprise</label><input id="nom-pro" type="text" maxlength="34" placeholder="Votre entreprise"><button type="submit">Voir</button></span></form>
    <div class="telephone" aria-hidden="true"><div class="tel-in">{dessins.main_derriere()}<div class="coque">{ecrans()}</div>{dessins.main_devant()}</div></div>
    <div class="etapes">
      <h2 class="etape" data-e="0">Il est 18 h 42. Quelqu'un a besoin de vous.</h2>
{etapes}
      <p class="note">Exemple d'objectif, pas une promesse de résultat.</p>
    </div>
    <p class="allo" aria-hidden="true">Allô ?</p>
    <div class="photo" aria-hidden="true"><i></i><img alt="" data-src="/img/couillon-facade.webp" width="1600" height="1200"></div>
    <i class="lueur" aria-hidden="true"></i>
  </div>
</section>

<section class="preuve" id="client">
  <div class="in">
    <div class="parole">
      <h2>Mon premier client, c'est Au Couillon, à Neufchâteau.</h2>
      <blockquote><p>« On n'avait pas de site, juste une page Facebook. Louis a analysé notre référencement, nous a montré ce qui n'allait pas et a créé notre site. »</p></blockquote>
      <p class="qui">Le patron d'Au Couillon, brasserie à Neufchâteau</p>
      <p class="fait">Le site tient sur une page : les plats, les horaires en direct et un bouton pour réserver. Il est prêt, il n'est pas encore en ligne.</p>
      <p class="actions"><a class="bouton" href="/mini-audit/">Et vous, vous en êtes où ?</a></p>
    </div>
    <figure class="demo"><div class="coque"><video muted loop playsinline preload="none" poster="/img/couillon-affiche.webp" width="390" height="844" aria-label="Le site créé pour Au Couillon, filmé sur un téléphone"><source src="/img/couillon-site.mp4" type="video/mp4"></video></div><figcaption>Le site d'Au Couillon, sur téléphone.</figcaption></figure>
  </div>
</section>

<section class="tarifs" id="offre">
  <div class="in">
    <h2 class="monte">Des prix clairs, sans engagement.</h2>
    <p class="chapo monte">Commencez par le mini-audit gratuit : vous voyez ce qui ne va pas sur votre site avant de payer quoi que ce soit.</p>
    <div class="echoppes">
{echoppes}
    </div>
    <div class="mentions">
      <p><strong>-30 % pendant 3 mois</strong> pour mes 3 premiers clients. En échange, je raconte notre travail sur ce site.</p>
      <p><strong>Je ne promets pas la 1re place.</strong> Personne ne peut. Je promets du travail livré et mesuré chaque mois.</p>
    </div>
  </div>
</section>

<section class="methode" id="deroule">
  <div class="in">
    <h2 class="monte">Simple, chaque mois.</h2>
    <ol class="poteau">
{methode}
    </ol>
  </div>
</section>

<section class="zones" id="zones">
  <div class="in">
    <div class="zones-texte">
      <h2 class="monte">En Wallonie, à Bruxelles et au Luxembourg.</h2>
      <p class="chapo monte">Artisans, commerces, agences, cabinets : si vos clients cherchent un métier et une ville, je peux vous aider.</p>
      <ul class="zones-liens">
        <li><a data-z="l" href="/referencement-liege/">Liège</a></li>
        <li><a data-z="w" href="/referencement-wallonie/">Wallonie</a></li>
        <li><a data-z="b" href="/referencement-bruxelles/">Bruxelles</a></li>
        <li><a data-z="x" href="/referencement-luxembourg/">Luxembourg</a></li>
      </ul>
    </div>
    {dessins.carte_zones()}
  </div>
</section>

<section class="louis" id="louis">
  <div class="in">
    <img src="/img/louis.jpg" alt="Louis Van Holm, fondateur de Foundmark" width="240" height="240" loading="lazy">
    <div>
      <blockquote><p>« Je m'appelle Louis. Je travaille seul : c'est moi qui fais votre audit, qui écris vos pages et qui décroche quand vous appelez. »</p></blockquote>
      <p class="actions"><a class="bouton" href="tel:{TEL_HREF}">Appeler Louis</a><a class="bouton trait" href="{LINKEDIN}" rel="me noopener">Mon LinkedIn</a></p>
    </div>
  </div>
</section>

<section class="exemples" id="exemples">
  <div class="in">
    <h2 class="monte">Jugez sur pièce.</h2>
    <p class="chapo monte">Trois articles écrits pour montrer la méthode. Ce ne sont pas des articles de clients.</p>
    <div class="feuilles">
{feuilles("h3")}
    </div>
  </div>
</section>

<section class="faq" id="faq">
  <div class="in">
    <h2 class="monte">Vos questions.</h2>
    <div class="questions">
{faq_html}
    </div>
  </div>
</section>

<section class="contact" id="contact">
  <div class="in">
    <h2 class="monte">Il est 8 h 05. On en parle ?</h2>
    <p class="chapo monte">C'est gratuit. Envoyez-moi l'adresse de votre site, je vous dis où vous en êtes.</p>
    <a class="numero" href="tel:{TEL_HREF}">{TEL}</a>
    <p class="actions"><a class="bouton encre" href="/mini-audit/">Demander mon mini-audit</a><a class="bouton trait" href="mailto:{EMAIL}">{EMAIL}</a></p>
  </div>
  <div class="matin" aria-hidden="true"><svg viewBox="-360 0 2780 760"><use href="#horizon"/><use href="#rue"/></svg></div>
</section>
</main>
""" + FOOTER
    write(path, page)


# ---------- Pages par zone ----------
ZONES = [
    {
        "slug": "referencement-liege",
        "name": "Liège",
        "nav": "Liège",
        "area": {"@type": "City", "name": "Liège"},
        "title": "Référencement à Liège pour PME et artisans | Foundmark",
        "desc": "Référencement Google et IA à Liège : être trouvé quand vos clients cherchent votre métier à Liège, sur Google, Maps et ChatGPT. Mini-audit gratuit.",
        "eyebrow": "Référencement à Liège · SEO + GEO",
        "h1": "Référencement à Liège : être trouvé <em>par vos clients liégeois</em>.",
        "lead": "Quand un Liégeois cherche un couvreur, un comptable ou une agence immobilière, il tape son besoin et « Liège » sur Google, ou il pose la question à ChatGPT. Foundmark aide les PME et artisans de Liège et de sa région à apparaître dans ces réponses.",
        "searches": ["couvreur liège", "prime toiture liège 2027", "comptable indépendant liège", "agence immobilière liège estimation", "menuisier châssis liège", "avocat droit du travail liège"],
        "communes": "Liège, Seraing, Herstal, Ans, Saint-Nicolas, Flémalle, Chaudfontaine, Esneux, Visé, Waremme, Huy, Verviers",
        "points": [
            ("Les annuaires occupent la première page", "Sur les recherches de services à Liège, les comparateurs et annuaires d'entreprises prennent souvent les premières places. Une PME passe devant avec une page dédiée à son métier à Liège et des articles qui répondent à une question précise."),
            ("Google Maps décide de beaucoup d'appels", "Pour « métier + Liège », les trois entreprises mises en avant sur la carte récoltent une grande partie des clics. Leur fiche Google est complète, active et riche en avis."),
            ("ChatGPT s'appuie sur ces mêmes fiches", "Quand on demande à ChatGPT une entreprise à Liège, il répond avec une liste tirée des fiches Google (adresse, note, nombre d'avis) et des pages qui expliquent clairement ce que fait l'entreprise. C'est ce que j'ai constaté en testant ces questions en décembre 2026."),
        ],
        "faq": [
            ("Travaillez-vous avec des entreprises de toute la province de Liège ?",
             "Oui : Liège et ses communes voisines, mais aussi Verviers, Huy, Waremme ou Visé. Le travail se fait à distance, par email et par téléphone, avec un rendez-vous si vous le souhaitez."),
            ("Combien coûte le référencement d'une PME à Liège avec Foundmark ?",
             "Le mini-audit est gratuit. L'audit complet Google + IA coûte 290 € HTVA, déduit du premier mois si vous continuez. Le suivi coûte 190 € HTVA par mois (Essentiel) ou 390 € HTVA par mois (Complet), sans engagement."),
            ("Faut-il une page par commune ?",
             "Pas forcément. Une page solide sur votre métier à Liège, puis des pages pour les communes où vous avez vraiment des chantiers ou des clients, valent mieux qu'une longue liste de pages copiées. Je vous propose les communes à cibler après le mini-audit."),
        ],
    },
    {
        "slug": "referencement-wallonie",
        "name": "Wallonie",
        "nav": "Wallonie",
        "area": {"@type": "AdministrativeArea", "name": "Wallonie"},
        "title": "Référencement Google et IA pour PME en Wallonie | Foundmark",
        "desc": "SEO + GEO pour les PME wallonnes : Namur, Charleroi, Mons, Verviers, Brabant wallon. Contenus, fiche Google et suivi dans ChatGPT. Dès 190 € HTVA par mois.",
        "eyebrow": "Référencement en Wallonie · SEO + GEO",
        "h1": "Référencement pour les PME <em>de Wallonie</em>.",
        "lead": "Namur, Charleroi, Mons, Verviers, Nivelles ou Arlon : vos clients cherchent un professionnel près de chez eux. Foundmark rend votre entreprise visible sur Google, dans Google Maps et dans les assistants IA, pour les villes où vous travaillez vraiment.",
        "searches": ["couvreur namur", "rénovation toiture charleroi rénopack", "fiduciaire mons", "géomètre bornage brabant wallon", "paysagiste verviers", "châssis tva 6 % wallonie"],
        "communes": "Namur, Charleroi, Mons, La Louvière, Tournai, Verviers, Nivelles, Wavre, Ottignies-Louvain-la-Neuve, Arlon, Marche-en-Famenne, Dinant",
        "points": [
            ("Les règles wallonnes changent vos sujets", "Fin des primes poste par poste, Rénopack, Rénoprêt, TVA à 6 % : vos clients se posent des questions propres à la Wallonie. Un article à jour sur leur situation les fait venir sur votre site plutôt que sur un portail généraliste."),
            ("Une ville principale, puis vos vraies zones", "Une page par ville où vous intervenez réellement, avec vos chantiers et vos délais, aide Google à vous proposer aux bons clients. Des pages copiées-collées font l'inverse."),
            ("Les IA lisent votre fiche Google et vos annuaires", "ChatGPT et les aperçus IA de Google citent des entreprises dont les coordonnées sont cohérentes partout et dont le site répond clairement aux questions. On travaille ces deux sources ensemble."),
        ],
        "faq": [
            ("Vous déplacez-vous en Wallonie ?",
             "Le travail se fait surtout à distance : un échange de 30 minutes au départ, puis des textes que vous relisez. Un rendez-vous chez vous reste possible si vous le préférez."),
            ("Mon entreprise travaille dans plusieurs provinces. Comment faire ?",
             "On part de la ville qui vous apporte le plus de clients, puis on ajoute des pages pour les autres zones, une à une, avec du contenu propre à chacune."),
            ("Que coûte le suivi ?",
             "190 € HTVA par mois pour 1 contenu et le suivi de votre fiche Google, ou 390 € HTVA par mois pour 2 contenus, les corrections du site et les annuaires. Sans engagement, préavis d'un mois."),
        ],
    },
    {
        "slug": "referencement-bruxelles",
        "name": "Bruxelles",
        "nav": "Bruxelles",
        "area": {"@type": "AdministrativeArea", "name": "Région de Bruxelles-Capitale"},
        "title": "Référencement à Bruxelles pour PME | Foundmark",
        "desc": "Référencement Google et IA à Bruxelles : apparaître quand vos clients cherchent votre métier dans leur commune, sur Google et ChatGPT. Mini-audit gratuit.",
        "eyebrow": "Référencement à Bruxelles · SEO + GEO",
        "h1": "Référencement à Bruxelles, <em>commune par commune</em>.",
        "lead": "À Bruxelles, vos clients cherchent souvent avec le nom de leur commune : « agence immobilière Schaerbeek », « plombier Ixelles », « comptable Uccle ». Foundmark aide les PME bruxelloises à apparaître sur ces recherches, dans Google Maps et dans les réponses des IA.",
        "searches": ["agence immobilière schaerbeek", "estimation appartement ixelles", "gestion locative uccle", "documents vente maison bruxelles", "comptable indépendant bruxelles", "avocat bail bruxelles"],
        "communes": "Bruxelles-Ville, Schaerbeek, Ixelles, Uccle, Etterbeek, Anderlecht, Molenbeek-Saint-Jean, Saint-Gilles, Forest, Woluwe-Saint-Lambert, Woluwe-Saint-Pierre, Auderghem, Jette",
        "points": [
            ("La commune compte autant que la ville", "Dans les recherches bruxelloises, ce sont souvent les entreprises qui ont une vraie page pour la commune visée qui passent devant. J'ai observé ce schéma en décembre 2026 sur des recherches immobilières à Schaerbeek."),
            ("Les questions des clients font la différence", "Prix au m², documents pour vendre, gestion locative, abattement : sur les recherches d'information, ce sont des articles complets qui sortent en premier, pas les pages d'accueil."),
            ("Une concurrence dense, donc des avis et une fiche soignée", "À Bruxelles, Google Maps affiche beaucoup d'entreprises pour le même besoin. Une fiche complète, des avis réguliers et un site qui répond aux questions vous font remonter, sur Google comme dans ChatGPT."),
        ],
        "faq": [
            ("Écrivez-vous en néerlandais ?",
             "Non, Foundmark rédige en français. Pour une version néerlandaise, je peux préparer des textes prêts à confier à un traducteur."),
            ("Combien coûte le référencement d'une PME à Bruxelles avec Foundmark ?",
             "Mini-audit gratuit, audit Google + IA à 290 € HTVA, puis 190 € ou 390 € HTVA par mois selon la formule, sans engagement."),
            ("Faut-il une page pour chacune des 19 communes ?",
             "Non. On cible d'abord les communes où vous avez réellement des clients ou des biens, avec du contenu propre à chacune. Des pages identiques pour 19 communes n'aident pas."),
        ],
    },
    {
        "slug": "referencement-luxembourg",
        "name": "Luxembourg",
        "nav": "Luxembourg",
        "area": {"@type": "Country", "name": "Luxembourg"},
        "title": "Référencement au Luxembourg pour PME | Foundmark",
        "desc": "Référencement Google et IA en français pour les PME du Luxembourg : contenus sur vos sujets locaux, fiche Google et suivi dans ChatGPT. Mini-audit gratuit.",
        "eyebrow": "Référencement au Luxembourg · SEO + GEO",
        "h1": "Référencement au Luxembourg, <em>en français</em>.",
        "lead": "Au Luxembourg, vos clients cherchent en français, en allemand ou en anglais, sur Google et de plus en plus dans ChatGPT. Foundmark prend en charge la partie francophone : des contenus précis sur les règles luxembourgeoises, votre fiche Google et la mesure de votre visibilité.",
        "searches": ["klimabonus fenêtres luxembourg", "fiduciaire luxembourg tva 2027", "nettoyage fin de bail luxembourg", "avocat bail habitation luxembourg", "menuisier esch-sur-alzette", "rénovation énergétique luxembourg aides"],
        "communes": "Luxembourg-Ville, Esch-sur-Alzette, Differdange, Dudelange, Bertrange, Strassen, Mamer, Hesperange, Ettelbruck, Diekirch, Mersch, Junglinster",
        "points": [
            ("Des sujets purement luxembourgeois", "Klimabonus, TVA, bail d'habitation : les règles diffèrent de la Belgique et de la France. Un article exact sur la situation luxembourgeoise répond à une question que les sites voisins traitent mal."),
            ("Les frontaliers cherchent aussi", "Une partie de vos clients vit en Belgique, en France ou en Allemagne. Des pages claires sur votre zone d'intervention et vos conditions évitent les demandes hors zone et rassurent les autres."),
            ("Une fiche Google cohérente partout", "Adresse, horaires et services identiques sur votre fiche Google, votre site et les annuaires : c'est ce que lisent Google Maps et les assistants IA pour vous recommander."),
        ],
        "faq": [
            ("Écrivez-vous en allemand ou en anglais ?",
             "Non, Foundmark rédige en français. Si votre clientèle est surtout germanophone ou anglophone, je vous le dirai honnêtement dès le mini-audit."),
            ("Les tarifs sont-ils les mêmes qu'en Belgique ?",
             "Oui : mini-audit gratuit, audit Google + IA à 290 € HTVA, puis 190 € ou 390 € HTVA par mois, sans engagement. La TVA applicable dépend de votre situation."),
            ("Vous connaissez les règles luxembourgeoises ?",
             "Chaque article s'appuie sur des sources officielles luxembourgeoises citées en bas de page, et vous relisez chaque texte avant publication. Un exemple : l'article sur le Klimabonus."),
        ],
    },
]


def zone_page(z):
    path = f"/{z['slug']}/"
    ld = [ORG,
          {"@type": "Service", "@id": BASE + path + "#service", "name": f"Référencement Google et IA à {z['name']}" if z["name"] != "Wallonie" else "Référencement Google et IA en Wallonie",
           "serviceType": "Référencement naturel (SEO) et référencement IA (GEO)", "provider": {"@id": f"{BASE}/#org"},
           "areaServed": z["area"], "description": z["desc"],
           "offers": [{"@type": "Offer", "name": n, "price": p, "priceCurrency": "EUR"} for n, p in
                      (("Mini-audit gratuit", "0"), ("Audit Google + IA", "290"), ("Essentiel (par mois)", "190"), ("Complet (par mois)", "390"))]},
          {"@type": "FAQPage", "@id": BASE + path + "#faq", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in z["faq"]]},
          crumbs_ld([("Accueil", "/"), (z["nav"], path)])]
    recherches = "".join(f"<li>{esc(s)}</li>" for s in z["searches"])
    points = "\n".join(f'        <div><dt>{esc(t)}</dt><dd>{esc(d)}</dd></div>' for t, d in z["points"])
    faq_html = "\n".join(f"<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>" for q, r in z["faq"])
    ou = f"en {z['name']}" if z["name"] == "Wallonie" else f"au {z['name']}" if z["name"] == "Luxembourg" else f"à {z['name']}"
    page = head(z["title"], z["desc"], path, ld) + entete_page(
        z["h1"].replace("<em>", "").replace("</em>", ""), esc(z["lead"]), fil=[("Accueil", "/"), (z["nav"], None)],
        apres='<p class="actions"><a class="bouton" href="/mini-audit/">Recevoir un mini-audit gratuit</a><a class="bouton trait" href="/#offre">Voir les formules</a></p>') + f"""<main id="contenu">
  <section class="recevez">
    <div class="in">
      <h2 class="monte">Ce qui compte {ou}.</h2>
      <dl class="reponses trois">
{points}
      </dl>
    </div>
  </section>
  <section class="recherches">
    <div class="in">
      <h2 class="monte">Ce que vos clients tapent.</h2>
      <ul class="pilules">{recherches}</ul>
      <p class="petit">Ce sont des exemples. Le mini-audit vérifie les vôtres, avec votre position actuelle.</p>
    </div>
  </section>
  <section class="aide">
    <div class="in">
      <h2 class="monte">Google, Maps et les IA, ensemble.</h2>
      <p class="chapo">Les mêmes formules partout, adaptées à votre ville et à votre métier.</p>
      <dl class="reponses">
        <div><dt>Des contenus sur les questions de vos clients</dt><dd>Des pages et des articles qui visent une recherche précise, avec {esc(z['name'])} ou votre commune quand c'est pertinent, et des sources officielles citées.</dd></div>
        <div><dt>Votre fiche Google suivie</dt><dd>Informations complètes, publications régulières, réponses aux avis : c'est elle qui décroche l'appel dans Google Maps.</dd></div>
        <div><dt>Un site que Google et les IA comprennent</dt><dd>Titres, descriptions, données structurées et liens internes corrigés au fil des mois.</dd></div>
        <div><dt>Une mesure honnête chaque mois</dt><dd>Vos positions sur les mêmes recherches et les mêmes questions posées à ChatGPT, sans promesse de première place.</dd></div>
      </dl>
      <p class="petit">Communes et villes où je peux cibler vos pages : {esc(z['communes'])}, et les autres selon vos chantiers et vos clients.</p>
      <p class="actions"><a class="bouton" href="/#offre">Audit à 290 €, suivi à 190 € ou 390 € HTVA par mois</a></p>
    </div>
  </section>
  <section class="faq" id="faq">
    <div class="in">
      <h2 class="monte">Référencement {ou} : vos questions.</h2>
      <div class="questions">
{faq_html}
      </div>
      <div class="suite">
        <h2>Où en est votre entreprise {ou} ?</h2>
        <p>Envoyez l'adresse de votre site : je vous dis gratuitement où vous apparaissez sur Google et dans ChatGPT pour votre métier, qui passe devant vous et ce qui vous freine.</p>
        <p class="actions"><a class="bouton" href="/mini-audit/">Demander mon mini-audit gratuit</a></p>
      </div>
      <p class="petit">Autres zones : {", ".join(f'<a href="/{o["slug"]}/">{esc(o["nav"])}</a>' for o in ZONES if o is not z)}.</p>
    </div>
  </section>
</main>
""" + FOOTER
    write(path, page)


def notfound_page():
    page = head("Page introuvable | Foundmark", "Cette page n'existe pas ou plus.", "/404.html", [ORG]).replace(
        '<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex">') + entete_page(
        "Cette rue ne mène nulle part.", "La page que vous cherchez n'existe pas ou plus. Le reste du site est toujours là.",
        apres='<p class="actions"><a class="bouton" href="/">Retour à l\'accueil</a><a class="bouton trait" href="/mini-audit/">Mini-audit gratuit</a></p>') + '<main id="contenu"></main>\n' + FOOTER
    (OUT / "404.html").write_text(typo(page))


def extras():
    pages = ["/"] + [f"/{z['slug']}/" for z in ZONES] + ["/mini-audit/", "/exemples/"] + [f"/exemples/{a['slug']}/" for a in ARTICLES]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"  <url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in pages]
    sm += [f"  <url><loc>{BASE}{p}</loc><lastmod>{CONSEILS_DATE}</lastmod></url>" for p in ["/conseils/"] + [f"/conseils/{a['slug']}/" for a in CONSEILS]]
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm) + "\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    (OUT / "CNAME").write_text("foundmark.be\n")
    (OUT / ".nojekyll").write_text("")
    llms = f"""# Foundmark

> Foundmark est un service de référencement Google et IA (SEO + GEO) pour PME en Wallonie, à Bruxelles et au Luxembourg, fondé par Louis Van Holm. Contenus qui répondent aux questions des clients, suivi de la fiche Google, corrections du site et mesure mensuelle des positions Google et des citations par les assistants IA.

- Contact : {EMAIL}, {TEL}
- Zones : Wallonie, Région de Bruxelles-Capitale, Luxembourg. Travail à distance, en français.
- Tarifs (HTVA) : audit Google + IA 290 € une fois (déduit du premier mois en cas de suivi) ; formule Essentiel 190 €/mois ; formule Complet 390 €/mois ; sans engagement, préavis d'un mois. Mini-audit gratuit.
- Foundmark ne garantit ni une première place sur Google ni une citation par une IA.

## Pages

- [Accueil, offre et questions fréquentes]({BASE}/): présentation, formules et tarifs, déroulé, FAQ
- [Mini-audit gratuit]({BASE}/mini-audit/): ce que contient le mini-audit et comment le demander
- [Exemples d'articles]({BASE}/exemples/): trois articles d'exemple rédigés par Foundmark
""" + "\n".join(f"- [{z['title'].split(' | ')[0]}]({BASE}/{z['slug']}/): {z['desc']}" for z in ZONES) + f"""
- [Profil LinkedIn du fondateur]({LINKEDIN})

## Exemples d'articles

""" + "\n".join(f"- [{a['title']}]({BASE}/exemples/{a['slug']}/): {a['teaser']}" for a in ARTICLES) + """

## Conseils

""" + "\n".join(f"- [{a['title']}]({BASE}/conseils/{a['slug']}/): {a['teaser']}" for a in CONSEILS) + "\n"
    (OUT / "llms.txt").write_text(llms)
    (OUT / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0e2230"/><text x="32" y="46" text-anchor="middle" font-family="Georgia,serif" font-size="40" font-style="italic" fill="#c9974a">F</text></svg>\n')


if __name__ == "__main__":
    for p in OUT.iterdir() if OUT.exists() else []:
        if p.name not in ("og.png", ".git"):
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    OUT.mkdir(exist_ok=True)
    (OUT / "style.css").write_text((SRC / "rue.css").read_text() + (SRC / "style.css").read_text())
    shutil.copy(SRC / "main.js", OUT / "main.js")
    shutil.copytree(SRC / "img", OUT / "img")
    shutil.copytree(SRC / "fonts", OUT / "fonts")
    (OUT / "logo.svg").write_text(dessins.logo())
    (OUT / "rue.svg").write_text(rue.fichier())
    for a in ARTICLES:
        article_page(a)
    examples_page()
    for a in CONSEILS:
        conseil_page(a)
    conseils_page()
    audit_page()
    for z in ZONES:
        zone_page(z)
    home_page()
    notfound_page()
    extras()
    print("ok")
