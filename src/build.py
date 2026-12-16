#!/usr/bin/env python3
"""Génère le site statique foundmark.be dans ../site à partir des gabarits ci-dessous."""
import html, json, pathlib, re, shutil, subprocess

SRC = pathlib.Path(__file__).parent
OUT = SRC.parent / "docs"
BASE = "https://foundmark.be"
TODAY = "2026-12-15"
EMAIL = "contact@foundmark.be"
TEL_HREF = "+32478034514"
TEL = "+32 478 03 45 14"
LINKEDIN = "https://www.linkedin.com/in/louis-van-holm-/"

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
        "sector": "Couvreur · Wallonie",
        "for": "une entreprise de toiture en Wallonie",
        "short": "Rénover sa toiture en Wallonie en 2027 : la fin des primes",
        "seo": "Toiture en Wallonie 2027 : Rénopack, Rénoprêt, fin des primes",
        "query": "prime toiture wallonie 2027",
        "teaser": "Depuis le 1er octobre 2026, les primes à la rénovation poste par poste ont pris fin. Rénopack, Rénoprêt, audit logement, TVA à 6 % : ce qui change pour refaire un toit.",
    },
    {
        "slug": "vendre-bruxelles-documents",
        "src": "immobilier-bxl-vendre-documents",
        "sector": "Agence immobilière · Bruxelles",
        "for": "une agence immobilière bruxelloise",
        "short": "Vendre à Bruxelles : les documents à préparer",
        "seo": "Vendre à Bruxelles en 2027 : les documents à préparer",
        "query": "documents vente maison bruxelles",
        "teaser": "PEB, attestation du sol, contrôle électrique, urbanisme, copropriété : la check-list du vendeur, et l'abattement qui intéresse l'acheteur.",
    },
    {
        "slug": "klimabonus-luxembourg-isolation-fenetres",
        "src": "renovation-menuiserie-lu-klimabonus",
        "sector": "Menuiserie et rénovation · Luxembourg",
        "for": "une entreprise de menuiserie et de rénovation au Luxembourg",
        "short": "Klimabonus 2026-2030 : ce que l'État rembourse",
        "seo": "Klimabonus 2026 : isolation et fenêtres au Luxembourg",
        "query": "klimabonus fenêtres luxembourg",
        "teaser": "Montants par m², conditions techniques, accord de principe avant travaux et, dès 2027, l'aide déduite de la facture.",
    },
]

FONTS_PRELOAD = ('<link rel="preload" href="/fonts/instrument-serif.woff2" as="font" type="font/woff2" crossorigin>\n'
                 '<link rel="preload" href="/fonts/instrument-sans.woff2" as="font" type="font/woff2" crossorigin>')


def esc(s):
    return html.escape(s, quote=True)


def head(title, desc, path, jsonld, og_type="website"):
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
<meta name="theme-color" content="#0e2230">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{FONTS_PRELOAD}
<link rel="stylesheet" href="/style.css">
<script>document.documentElement.classList.add("js")</script>
<script src="/main.js" defer></script>
<script type="application/ld+json">
{ld}
</script>
</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>
<div class="progress" aria-hidden="true"><i></i></div>
"""


NAV = f"""<div class="nav">
  <a class="logo" href="/" aria-label="Foundmark, accueil">Found<em>mark</em></a>
  <nav aria-label="Navigation principale">
    <a href="/#offre">Offre</a>
    <a href="/exemples/">Exemples d'articles</a>
    <a href="/#faq">Questions</a>
    <a class="pill" href="/mini-audit/">Mini-audit gratuit</a>
  </nav>
</div>"""

FOOTER = f"""<footer>
  <div class="in">
    <div>
      <a class="logo" href="/">Found<em style="color:var(--brass-hi)">mark</em></a>
      <p>Référencement Google et IA pour PME en Wallonie, à Bruxelles et au Luxembourg. Fondé par Louis Van Holm.</p>
    </div>
    <div>
      <h2>Pages</h2>
      <ul>
        <li><a href="/#offre">Offre et tarifs</a></li>
        <li><a href="/exemples/">Exemples d'articles</a></li>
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
  </div>
</footer>
<div class="sticky-cta" aria-label="Contact rapide"><a class="btn line" href="tel:{TEL_HREF}">Appeler</a><a class="btn primary" href="/mini-audit/">Mini-audit gratuit</a></div>
</body>
</html>
"""


def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + p} for i, (n, p) in enumerate(items)]}


def typo(s):
    """Espaces insécables avant : ? ! ; (typographie française), hors balises."""
    return re.sub(r"(>[^<]*)", lambda m: re.sub(r" ([:?!;»€%])", "\u00a0\\1", m.group(1)).replace("« ", "«\u00a0"), s)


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
                "inLanguage": "fr", "datePublished": TODAY, "dateModified": TODAY, "wordCount": words,
                "author": {"@type": "Person", "@id": f"{BASE}/#louis", "name": "Louis Van Holm", "worksFor": {"@id": f"{BASE}/#org"}},
                "publisher": {"@id": f"{BASE}/#org"}, "mainEntityOfPage": BASE + path, "image": f"{BASE}/og.png"},
          crumbs_ld([("Accueil", "/"), ("Exemples d'articles", "/exemples/"), (a["short"], path)])]
    page = head(f"{a['seo']} | Foundmark", meta, path, ld, "article") + f"""<header class="hero">
  <div class="in">
    {NAV}
    <div class="page-hero narrow">
      <ol class="crumbs"><li><a href="/">Accueil</a></li><li><a href="/exemples/">Exemples d'articles</a></li><li aria-current="page">{esc(a['sector'])}</li></ol>
      <p class="eyebrow" style="margin-top:28px">Exemple d'article · {esc(a['sector'])}</p>
      <h1>{esc(title)}</h1>
      <p class="byline">Par Louis Van Holm, Foundmark · Informations vérifiées le 3 décembre 2026 · Environ {round(words, -2):,} mots</p>
    </div>
  </div>
</header>
<main id="contenu">
  <div class="in narrow" style="padding-bottom:96px">
    <article class="article">
      <p class="callout"><strong>Exemple de travail.</strong> J'ai rédigé cet article pour montrer ce que j'écris pour {esc(a['for'])}. Il n'a été publié chez aucun client. Recherche Google visée : <strong>{esc(a['query'])}</strong>. Il s'agit d'une information générale, à jour à la date indiquée : vérifiez votre situation auprès des sources officielles citées en bas de page.</p>
{bh}
      <div class="sources">
{sh}
      </div>
      <div class="endcta">
        <strong style="font-size:1.15rem">Le même travail pour votre entreprise ?</strong>
        <p>Envoyez l'adresse de votre site : je vous dis gratuitement où vous apparaissez sur Google et dans ChatGPT pour votre métier et votre ville, et quels sujets vous feraient gagner des visites.</p>
        <a class="btn primary" href="/mini-audit/">Demander mon mini-audit gratuit</a>
      </div>
    </article>
  </div>
</main>
""" + FOOTER
    write(path, page)


# ---------- Liste des exemples ----------
def excerpt_cards(level="h3", short=False):
    out = []
    for a in ARTICLES:
        if short:
            out.append(f"""<a class="excerpt reveal" href="/exemples/{a['slug']}/">
          <p class="pt">{esc(a['sector'])}</p>
          <{level}>{esc(a['title'])}</{level}>
          <span class="more">Lire →</span>
        </a>""")
            continue
        out.append(f"""<a class="excerpt reveal" href="/exemples/{a['slug']}/">
          <p class="pt">{esc(a['sector'])}</p>
          <{level}>{esc(a['title'])}</{level}>
          <p>{esc(a['teaser'])}</p>
          <p class="pt" style="color:var(--muted);font-weight:400;letter-spacing:.04em;text-transform:none;font-size:.82rem">Recherche visée : <b>{esc(a['query'])}</b></p>
          <span class="more">Lire l'article →</span>
        </a>""")
    return "\n".join(out)


def examples_page():
    path = "/exemples/"
    desc = "Trois articles d'exemple rédigés par Foundmark pour des PME : toiture en Wallonie, agence immobilière à Bruxelles, rénovation au Luxembourg."
    ld = [ORG, {"@type": "CollectionPage", "@id": BASE + path, "name": "Exemples d'articles", "description": desc,
                "isPartOf": {"@id": f"{BASE}/#site"},
                "hasPart": [{"@id": f"{BASE}/exemples/{a['slug']}/#article"} for a in ARTICLES]},
          crumbs_ld([("Accueil", "/"), ("Exemples d'articles", path)])]
    page = head("Exemples d'articles pour PME | Foundmark", desc, path, ld) + f"""<header class="hero">
  <div class="in">
    {NAV}
    <div class="page-hero narrow">
      <p class="eyebrow">Exemples d'articles</p>
      <h1>Ce que vous <em>recevriez</em>.</h1>
      <p class="lead">Trois articles écrits pour montrer le ton et la méthode, un par type d'entreprise. Chacun vise une recherche précise que tapent vos clients, répond à leur question avec des sources officielles, et se termine par un appel à l'action vers l'entreprise.</p>
    </div>
  </div>
</header>
<main id="contenu">
  <section>
    <div class="in">
      <div class="cards">
{excerpt_cards("h2")}
      </div>
      <p class="small" style="margin-top:32px">Ces articles n'ont été publiés chez aucun client. Ils sont à jour au 3 décembre 2026 ; les règles qu'ils décrivent peuvent évoluer.</p>
    </div>
  </section>
</main>
""" + FOOTER
    write(path, page)


# ---------- Mini-audit ----------
def audit_page():
    path = "/mini-audit/"
    desc = "Mini-audit gratuit : où votre entreprise apparaît sur Google et dans ChatGPT pour votre métier et votre ville, qui passe devant vous et ce qui vous freine."
    subject = "Mini-audit gratuit"
    body = "Bonjour,\n\nJe souhaite recevoir un mini-audit gratuit.\n\nSite internet : \nMétier : \nVille ou zone : \nTéléphone (facultatif) : \n\nMerci,\n"
    from urllib.parse import quote
    mailto = f"mailto:{EMAIL}?subject={quote(subject)}&body={quote(body)}"
    ld = [ORG, {"@type": "Service", "@id": BASE + path + "#service", "name": "Mini-audit gratuit Google + IA",
                "provider": {"@id": f"{BASE}/#org"}, "description": desc, "areaServed": ORG["areaServed"],
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}},
          crumbs_ld([("Accueil", "/"), ("Mini-audit gratuit", path)])]
    page = head("Mini-audit gratuit Google et IA | Foundmark", desc, path, ld) + f"""<header class="hero">
  <div class="in">
    {NAV}
    <div class="page-hero narrow">
      <p class="eyebrow">Gratuit, sans engagement</p>
      <h1>Votre mini-audit <em>Google + IA</em>.</h1>
      <p class="lead">Envoyez votre site, votre métier et votre ville. Je vous réponds personnellement avec ce qui vous fait perdre des clients sur Google et ChatGPT.</p>
      <div class="cta"><a class="btn primary" href="{esc(mailto)}">Demander par email</a><a class="btn line" href="tel:{TEL_HREF}">Appeler le {TEL}</a></div>
    </div>
  </div>
</header>
<main id="contenu">
  <section>
    <div class="in">
      <div class="why-grid">
        <div>
          <div class="head reveal" style="margin-bottom:28px">
            <p class="eyebrow">Ce que vous recevez</p>
            <h2>Quatre réponses <em>concrètes</em>.</h2>
          </div>
          <ul class="checks">
            <li><strong>Où vous apparaissez sur Google</strong><span>Votre position sur les recherches « métier + ville » que tapent vos clients, sur le site et dans Google Maps.</span></li>
            <li><strong>Si les IA vous citent</strong><span>Quelques questions de vos clients posées à ChatGPT et aux assistants IA : êtes-vous cité, et qui l'est à votre place ?</span></li>
            <li><strong>Qui passe devant vous</strong><span>Les concurrents les mieux placés, et ce qu'ils ont que votre site n'a pas encore.</span></li>
            <li><strong>Ce qui vous freine</strong><span>Les points de votre site et de votre fiche Google qui pèsent sur votre visibilité, classés par importance.</span></li>
          </ul>
        </div>
        <div class="mailbox">
          <p class="eyebrow">Comment demander</p>
          <p>Le plus simple : un email à <a href="{esc(mailto)}"><strong>{EMAIL}</strong></a> avec ces informations.</p>
          <pre>Site internet :
Métier :
Ville ou zone :
Téléphone (facultatif) :</pre>
          <p>Vous préférez en parler ? Appelez-moi au <a href="tel:{TEL_HREF}"><strong>{TEL}</strong></a>.</p>
          <p class="small">Vos coordonnées servent uniquement à vous répondre. Elles ne sont ni revendues ni ajoutées à une liste d'envoi.</p>
        </div>
      </div>
    </div>
  </section>
  <section class="paper">
    <div class="in narrow">
      <div class="head reveal">
        <p class="eyebrow">Et ensuite ?</p>
        <h2>Rien d'obligatoire.</h2>
        <p class="sub">Le mini-audit est à vous. Pour aller plus loin : audit complet à 290 € HTVA (déduit du 1er mois de suivi), et premier article offert.</p>
      </div>
      <div class="cta" style="margin-top:0"><a class="btn ink" href="/#offre">Voir les formules</a><a class="btn ink" href="{esc(mailto)}">Demander mon mini-audit</a></div>
    </div>
  </section>
</main>
""" + FOOTER
    write(path, page)


# ---------- Accueil ----------
FAQ = [
    ("Qu'est-ce que le GEO ?",
     "C'est le référencement dans les assistants comme ChatGPT, Perplexity ou Gemini. Ils s'appuient sur des pages qui répondent clairement aux questions, sur votre fiche Google et sur les annuaires. Je travaille ces sources-là."),
    ("Combien coûte un accompagnement Foundmark ?",
     "Mini-audit : gratuit. Audit Google + IA : 290 € HTVA une fois, déduit du premier mois si vous continuez. Suivi : 190 € HTVA/mois (Essentiel) ou 390 € HTVA/mois (Complet), sans engagement, préavis d'un mois."),
    ("Garantissez-vous la première place sur Google ou une citation par ChatGPT ?",
     "Non, personne ne contrôle ces résultats. Je m'engage sur des livrables datés et une mesure chaque mois, sur les mêmes recherches et les mêmes questions."),
    ("Que contient le mini-audit gratuit ?",
     "Votre position sur Google et Maps pour votre métier et votre ville, quelques questions testées sur les IA, les concurrents devant vous et ce qui vous freine. Envoyez simplement l'adresse de votre site à contact@foundmark.be."),
]


def order_link(formule):
    from urllib.parse import quote
    body = f"Bonjour Louis,\n\nLa formule {formule} m'intéresse.\n\nSite internet : \nMétier : \nVille : \nTéléphone : \n\nMerci,\n"
    return f"mailto:{EMAIL}?subject={quote('Foundmark : ' + formule)}&body={quote(body)}"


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
    ex_list = "\n".join(f'        <li><a href="/exemples/{a["slug"]}/"><span>{esc(a["sector"])}</span>{esc(a["title"])}</a></li>' for a in ARTICLES)
    page = head("Référencement Google et IA pour PME à Liège et Bruxelles | Foundmark", desc, path, ld) + f"""<header class="hero home">
  <div class="in">
    {NAV}
    <div class="hero-grid">
      <div>
        <h1>Quand quelqu'un cherche « couvreur Liège », c'est vous qu'il doit trouver.</h1>
        <p class="lead">Je m'appelle Louis Van Holm. J'aide les artisans et les PME de Wallonie, de Bruxelles et du Luxembourg à remonter sur Google, et à être proposés quand leurs clients posent la question à ChatGPT.</p>
        <div class="cta">
          <a class="btn primary" href="/mini-audit/">Demander mon mini-audit gratuit</a>
        </div>
        <p class="callme">Ou appelez-moi directement au <a href="tel:{TEL_HREF}">{TEL}</a>.</p>
      </div>
      <figure class="portrait">
        <img src="/img/louis-portrait.jpg" alt="Louis Van Holm, fondateur de Foundmark" width="360" height="480">
        <figcaption>Louis Van Holm. Je travaille seul : c'est moi qui réponds au téléphone.</figcaption>
      </figure>
    </div>
  </div>
</header>

<main id="contenu">
  <section id="apport">
    <div class="in split">
      <div class="split-head">
        <h2>Ce que je fais pour vous</h2>
        <p class="sub">Pas de jargon, pas de tableau de bord à 40 onglets. Du travail concret, que vous pouvez relire.</p>
      </div>
      <ol class="plain-list">
        <li><h3>J'écris les pages que vos clients cherchent</h3><p>Un propriétaire qui se demande quelles primes existent pour sa toiture tape sa question sur Google. J'écris la page qui y répond, sur votre site, avec votre nom.</p></li>
        <li><h3>Je m'occupe de votre fiche Google</h3><p>Sur Google Maps, c'est souvent elle qu'on voit avant votre site. Je la complète, je publie dessus chaque semaine et je vous aide à répondre aux avis.</p></li>
        <li><h3>Je vérifie ce que dit ChatGPT</h3><p>De plus en plus de gens lui demandent conseil. Chaque mois, je lui pose les questions de vos clients et je note s'il parle de vous.</p></li>
        <li><h3>Je corrige ce qui gêne Google</h3><p>Les titres des pages, la vitesse sur téléphone, les informations cachées que Google lit. Vos visiteurs ne les voient pas, Google si.</p></li>
      </ol>
    </div>
  </section>

  <section class="example-band">
    <div class="in example">
      <div>
        <p class="kicker">Un exemple</p>
        <h2>Une page écrite pour un couvreur wallon</h2>
        <p class="sub">Elle vise la recherche « prime toiture wallonie 2027 » et explique les nouvelles aides en langage simple, sources officielles à l'appui. C'est ce genre de page que je prépare chaque mois.</p>
        <a class="textlink" href="/exemples/toiture-wallonie-renopack-2027/">Lire la page complète</a>
      </div>
      <a class="page-sample" href="/exemples/toiture-wallonie-renopack-2027/" aria-label="Lire l'exemple : rénover sa toiture en Wallonie en 2027">
        <span class="url">votre-site.be/primes-toiture-2027</span>
        <strong>Rénover sa toiture en Wallonie en 2027 : ce qui a changé avec la fin des primes</strong>
        <span class="excerpt-text">Depuis le 1er octobre 2026, les primes à la rénovation poste par poste ont pris fin. Rénopack, Rénoprêt, audit logement, TVA à 6 % : voici ce qui change pour refaire un toit.</span>
      </a>
    </div>
  </section>

  <section id="secteurs">
    <div class="in">
      <p class="big-line">Je travaille surtout avec des couvreurs, des menuisiers, des agences immobilières, des fiduciaires et des avocats. À <a href="/referencement-liege/">Liège</a>, ailleurs en <a href="/referencement-wallonie/">Wallonie</a>, à <a href="/referencement-bruxelles/">Bruxelles</a> et au <a href="/referencement-luxembourg/">Luxembourg</a>.</p>
    </div>
  </section>

  <section id="offre" class="tarifs">
    <div class="in">
      <h2>Tarifs</h2>
      <p class="sub">Hors TVA. Sans engagement, avec un mois de préavis.</p>
      <div class="price-rows">
        <div class="prow">
          <div><h3>Mini-audit</h3><p>Je regarde où vous apparaissez sur Google et ChatGPT pour votre métier et votre ville, et je vous l'envoie par email.</p></div>
          <p class="amount">Gratuit</p>
          <a class="btn line-dark" href="/mini-audit/">Demander</a>
        </div>
        <div class="prow">
          <div><h3>Audit Google + IA</h3><p>Le bilan complet en 5 jours ouvrés, avec un plan d'actions et un appel de 30 minutes. Déduit du premier mois si on continue ensemble.</p></div>
          <p class="amount">290 €<small>une fois</small></p>
          <a class="btn line-dark" href="{esc(order_link('Audit Google + IA'))}">Commander</a>
        </div>
        <div class="prow">
          <div><h3>Essentiel</h3><p>Une page ou un article par mois, votre fiche Google suivie, et le test ChatGPT sur 10 questions.</p></div>
          <p class="amount">190 €<small>par mois</small></p>
          <a class="btn line-dark" href="{esc(order_link('Essentiel'))}">Choisir</a>
        </div>
        <div class="prow pick">
          <div><h3>Complet</h3><p>Deux pages par mois, les corrections du site, la fiche Google, le test ChatGPT sur 20 questions et un appel de 15 minutes chaque mois.</p></div>
          <p class="amount">390 €<small>par mois</small></p>
          <a class="btn primary" href="{esc(order_link('Complet'))}">Choisir</a>
        </div>
      </div>
      <div class="notes">
        <p><strong>Le premier article est offert.</strong> S'il ne vous convient pas, on s'arrête là et vous ne payez rien.</p>
        <p>Mes trois premiers clients ont 30 % de réduction pendant trois mois, en échange d'un avis.</p>
        <p>Je ne promets pas la première place sur Google. Personne ne peut le faire honnêtement. Je vous montre chaque mois ce que j'ai fait et ce qui a bougé.</p>
      </div>
    </div>
  </section>

  <section id="deroule">
    <div class="in split">
      <div class="split-head"><h2>Comment on travaille</h2></div>
      <ol class="steps-plain">
        <li>On s'appelle une demi-heure. Vous me parlez de votre métier et des questions que vos clients vous posent.</li>
        <li>Je vous propose les sujets du mois. Vous gardez ceux qui vous parlent.</li>
        <li>Vous relisez chaque texte avant qu'il soit en ligne. Il reste à vous.</li>
        <li>En fin de mois, vous recevez une page de compte rendu : ce qui a été fait, ce qui a changé.</li>
      </ol>
    </div>
  </section>

  <section id="exemples" class="examples-plain">
    <div class="in">
      <h2>Trois exemples de pages</h2>
      <p class="sub">Écrits pour montrer ma méthode. Ce ne sont pas des articles de clients.</p>
      <ul class="ex-list">
{ex_list}
      </ul>
    </div>
  </section>

  <section id="faq">
    <div class="in narrow">
      <h2>Questions fréquentes</h2>
      <div class="faq">
{faq_html}
      </div>
    </div>
  </section>

  <section class="contact-plain" id="contact">
    <div class="in">
      <h2>Le plus simple : envoyez-moi l'adresse de votre site.</h2>
      <p class="sub">Je regarde où vous en êtes et je vous réponds moi-même, gratuitement.</p>
      <div class="cta"><a class="btn primary" href="/mini-audit/">Demander mon mini-audit</a></div>
      <p class="contact-line"><a href="mailto:{EMAIL}">{EMAIL}</a> <span aria-hidden="true">·</span> <a href="tel:{TEL_HREF}">{TEL}</a> <span aria-hidden="true">·</span> <a href="{LINKEDIN}" rel="me noopener">LinkedIn</a></p>
    </div>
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


def zone_links(current=None):
    return "".join(f'<li><a href="/{z["slug"]}/">{esc(z["nav"])}</a></li>' for z in ZONES if z["slug"] != current)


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
    searches = "".join(f"<li>{esc(s)}</li>" for s in z["searches"])
    points = "\n".join(f'<li><strong>{esc(t)}</strong><span>{esc(d)}</span></li>' for t, d in z["points"])
    faq_html = "\n".join(f"<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>" for q, r in z["faq"])
    page = head(z["title"], z["desc"], path, ld) + f"""<header class="hero">
  <div class="in">
    {NAV}
    <div class="page-hero narrow">
      <ol class="crumbs"><li><a href="/">Accueil</a></li><li aria-current="page">{esc(z['nav'])}</li></ol>
      <p class="eyebrow" style="margin-top:28px">{esc(z['eyebrow'])}</p>
      <h1>{z['h1']}</h1>
      <p class="lead">{esc(z['lead'])}</p>
      <div class="cta"><a class="btn primary" href="/mini-audit/">Recevoir un mini-audit gratuit</a><a class="btn line" href="/#offre">Voir les formules</a></div>
    </div>
  </div>
</header>
<main id="contenu">
  <section>
    <div class="in">
      <div class="why-grid">
        <div>
          <div class="head reveal" style="margin-bottom:28px">
            <p class="eyebrow">Ce qui compte à {esc(z['name'])}</p>
            <h2>Trois constats <em>sur le terrain</em>.</h2>
          </div>
          <ul class="checks">
{points}
          </ul>
        </div>
        <div class="sector reveal c1">
          <div><p class="trade">Exemples de recherches</p><p class="city">{esc(z['name'])}</p></div>
          <ul>{searches}</ul>
          <p class="small">Exemples de recherches que tapent les clients d'une PME. Le mini-audit vérifie les vôtres, avec votre position actuelle.</p>
        </div>
      </div>
    </div>
  </section>
  <section class="paper">
    <div class="in">
      <div class="head reveal">
        <p class="eyebrow">Ce que je fais pour vous</p>
        <h2>Google, Maps et IA, <em>ensemble</em>.</h2>
        <p class="sub">Les mêmes formules partout, adaptées à votre ville et à votre métier.</p>
      </div>
      <ul class="checks">
        <li><strong>Des contenus sur les questions de vos clients</strong><span>Pages et articles qui visent une recherche précise, avec {esc(z['name'])} ou votre commune quand c'est pertinent, et des sources officielles citées.</span></li>
        <li><strong>Votre fiche Google suivie</strong><span>Informations complètes, publications régulières, réponse aux avis : c'est elle qui décroche l'appel dans Google Maps.</span></li>
        <li><strong>Un site que Google et les IA comprennent</strong><span>Titres, descriptions, données structurées et liens internes corrigés au fil des mois.</span></li>
        <li><strong>Une mesure honnête chaque mois</strong><span>Vos positions sur les mêmes recherches et les mêmes questions posées à ChatGPT, sans promesse de première place.</span></li>
      </ul>
      <p class="small" style="margin-top:24px">Communes et villes où je peux cibler vos pages : {esc(z['communes'])}, et les autres selon vos chantiers et vos clients.</p>
      <div class="cta" style="margin-top:20px"><a class="btn ink" href="/#offre">Formules : 290 € l'audit, 190 € ou 390 € HTVA par mois</a></div>
    </div>
  </section>
  <section id="faq">
    <div class="in narrow">
      <div class="head reveal">
        <p class="eyebrow">Questions fréquentes</p>
        <h2>Référencement à {esc(z['name'])} : <em>vos questions</em>.</h2>
      </div>
      <div class="faq">
{faq_html}
      </div>
      <div class="endcta">
        <strong style="font-size:1.15rem">Où en est votre entreprise à {esc(z['name'])} ?</strong>
        <p>Envoyez l'adresse de votre site : je vous dis gratuitement où vous apparaissez sur Google et dans ChatGPT pour votre métier, qui passe devant vous et ce qui vous freine.</p>
        <a class="btn primary" href="/mini-audit/">Demander mon mini-audit gratuit</a>
      </div>
      <p class="small" style="margin-top:28px">Autres zones : <span class="zone-links">{" · ".join(f'<a href="/{o["slug"]}/">{esc(o["nav"])}</a>' for o in ZONES if o is not z)}</span></p>
    </div>
  </section>
</main>
""" + FOOTER
    write(path, page)


def notfound_page():
    page = head("Page introuvable | Foundmark", "Cette page n'existe pas ou plus.", "/404.html", [ORG]).replace(
        '<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex">') + f"""<header class="hero">
  <div class="in">
    {NAV}
    <div class="page-hero narrow">
      <p class="eyebrow">Erreur 404</p>
      <h1>Cette page <em>n'existe pas</em>.</h1>
      <div class="cta"><a class="btn primary" href="/">Retour à l'accueil</a><a class="btn line" href="/mini-audit/">Mini-audit gratuit</a></div>
    </div>
  </div>
</header>
""" + FOOTER
    (OUT / "404.html").write_text(typo(page))


def extras():
    pages = ["/"] + [f"/{z['slug']}/" for z in ZONES] + ["/mini-audit/", "/exemples/"] + [f"/exemples/{a['slug']}/" for a in ARTICLES]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"  <url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in pages]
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
""" + "\n".join(f"- [{z['title'].split(' | ')[0]}]({BASE}/{z['slug']}/): {z['desc']}" for z in ZONES) + """
- [Profil LinkedIn du fondateur]({LINKEDIN})

## Exemples d'articles

""" + "\n".join(f"- [{a['title']}]({BASE}/exemples/{a['slug']}/): {a['teaser']}" for a in ARTICLES) + "\n"
    (OUT / "llms.txt").write_text(llms)
    (OUT / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0e2230"/><text x="32" y="46" text-anchor="middle" font-family="Georgia,serif" font-size="40" font-style="italic" fill="#c9974a">F</text></svg>\n')


if __name__ == "__main__":
    for p in OUT.iterdir() if OUT.exists() else []:
        if p.name not in ("fonts", "og.png", ".git"):
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    OUT.mkdir(exist_ok=True)
    shutil.copy(SRC / "style.css", OUT / "style.css")
    shutil.copy(SRC / "main.js", OUT / "main.js")
    shutil.copytree(SRC / "img", OUT / "img")
    for a in ARTICLES:
        article_page(a)
    examples_page()
    audit_page()
    for z in ZONES:
        zone_page(z)
    home_page()
    notfound_page()
    extras()
    print("ok")
