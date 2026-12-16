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
     "C'est le référencement dans les assistants IA (ChatGPT, Perplexity, Gemini, aperçus IA de Google). Il repose sur des pages qui répondent clairement aux questions de vos clients, des données structurées, et des informations cohérentes sur votre fiche Google et dans les annuaires que ces outils lisent."),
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
    page = head("Référencement Google et IA pour PME à Liège et Bruxelles | Foundmark", desc, path, ld) + f"""<header class="hero">
  <div class="in">
    {NAV}
    <div class="hero-grid">
      <div>
        <p class="eyebrow">Référencement Google et IA pour PME · Liège, Bruxelles, Luxembourg</p>
        <h1 class="h1-grad">Vos clients vous cherchent. <em>Qu'ils vous trouvent.</em></h1>
        <p class="lead">Ils tapent « votre métier + votre ville » sur Google ou ChatGPT. Aujourd'hui, ils tombent souvent sur vos concurrents.</p>
        <div class="cta">
          <a class="btn primary" href="/mini-audit/">Mon mini-audit gratuit</a>
          <a class="btn line" href="tel:{TEL_HREF}">Appeler Louis</a>
        </div>
        <ul class="trust"><li>Gratuit</li><li>Sans engagement</li><li>Réponse personnelle</li></ul>
        <ul class="cities" aria-label="Zones couvertes"><li><a href="/referencement-liege/">Liège</a></li><li><a href="/referencement-wallonie/">Wallonie</a></li><li><a href="/referencement-bruxelles/">Bruxelles</a></li><li><a href="/referencement-luxembourg/">Luxembourg</a></li></ul>
      </div>
      <div class="demo" aria-hidden="true">
        <div class="glow g1"></div><div class="glow g2"></div>
        <div class="win serp">
          <div class="bar"><span></span><span></span><span></span></div>
          <div class="q"><svg viewBox="0 0 24 24" width="16" height="16"><circle cx="10" cy="10" r="6" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M15 15l5 5" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg><span class="typed">couvreur liège</span></div>
          <div class="res r1"><i class="fav"></i><div><b class="mine">Votre entreprise · Toiture à Liège</b><small>Rénover sa toiture en 2027 : Rénopack ou Rénoprêt ?</small></div><em class="badge">Votre page</em></div>
          <div class="res r2"><i class="fav"></i><div><b></b><small></small></div></div>
          <div class="res r3"><i class="fav"></i><div><b></b><small></small></div></div>
        </div>
        <div class="win ai">
          <p class="who"><span class="spark">✦</span> Assistant IA</p>
          <p class="ans">Pour refaire une toiture à Liège, plusieurs couvreurs expliquent clairement les nouvelles aides 2027, dont <mark>Votre entreprise</mark>…<span class="cite">1</span></p>
        </div>
        <p class="demo-cap">Illustration : l'objectif visé, pas une promesse de résultat</p>
      </div>
    </div>
  </div>
</header>
<div class="marquee" aria-hidden="true"><div class="track-m"><span>Couvreurs</span><span>Agences immobilières</span><span>Menuisiers</span><span>Fiduciaires</span><span>Avocats</span><span>Géomètres</span><span>Paysagistes</span><span>Architectes</span><span>Liège</span><span>Bruxelles</span><span>Namur</span><span>Luxembourg</span><span>Charleroi</span><span>Verviers</span><span>Couvreurs</span><span>Agences immobilières</span><span>Menuisiers</span><span>Fiduciaires</span><span>Avocats</span><span>Géomètres</span><span>Paysagistes</span><span>Architectes</span><span>Liège</span><span>Bruxelles</span><span>Namur</span><span>Luxembourg</span><span>Charleroi</span><span>Verviers</span></div></div>

<main id="contenu">
  <section id="apport">
    <div class="in">
      <div class="head reveal">
        <p class="eyebrow">Ce que je fais pour vous</p>
        <h2>Quatre choses, <em>concrètement</em>.</h2>
      </div>
      <div class="visuals">
        <div class="vcard reveal">
          <div class="vis vis-google" aria-hidden="true">
            <div class="vq"><i></i>couvreur liège</div>
            <div class="vr"><b></b><s></s></div>
            <div class="vr me"><b>Votre entreprise</b><s></s></div>
            <div class="vr"><b></b><s></s></div>
          </div>
          <h3>Vous faire sortir sur Google</h3>
          <p>Des pages sur ce que vos clients cherchent.</p>
        </div>
        <div class="vcard reveal">
          <div class="vis vis-maps" aria-hidden="true">
            <span class="pin"></span><span class="pin p2"></span><span class="pin me"></span>
            <div class="mcard"><b>Votre entreprise</b><span class="stars">★★★★★</span><small>Ouvert · Appeler</small></div>
          </div>
          <h3>Une fiche Google qui fait appeler</h3>
          <p>Photos, posts, avis répondus.</p>
        </div>
        <div class="vcard reveal">
          <div class="vis vis-ai" aria-hidden="true">
            <p class="bq">Un bon couvreur à Liège ?</p>
            <p class="ba"><span class="spark">✦</span> Je vous conseille <mark>Votre entreprise</mark>…</p>
          </div>
          <h3>Être cité par ChatGPT</h3>
          <p>Testé chaque mois, preuves à l'appui.</p>
        </div>
        <div class="vcard reveal">
          <div class="vis vis-speed" aria-hidden="true">
            <div class="gauge"><svg viewBox="0 0 120 70"><path d="M10 64a50 50 0 0 1 100 0" fill="none" stroke="currentColor" stroke-opacity=".15" stroke-width="10" stroke-linecap="round"/><path class="arc" d="M10 64a50 50 0 0 1 100 0" fill="none" stroke="url(#gg)" stroke-width="10" stroke-linecap="round"/><defs><linearGradient id="gg"><stop offset="0" stop-color="#e0785f"/><stop offset="1" stop-color="#2f9e95"/></linearGradient></defs></svg><strong>98</strong></div>
            <small>Vitesse mobile</small>
          </div>
          <h3>Un site sans erreurs</h3>
          <p>Rapide, propre, lisible par Google.</p>
        </div>
      </div>
      <div class="cta-inline reveal"><p>Où en êtes-vous aujourd'hui ?</p><a class="btn ink" href="/mini-audit/">Le savoir gratuitement</a></div>
    </div>
  </section>

  <section class="stats-band" aria-label="En bref">
    <div class="in stats">
      <div class="stat reveal"><strong class="count" data-to="3">3</strong><span>régions couvertes : Wallonie, Bruxelles, Luxembourg</span></div>
      <div class="stat reveal"><strong class="count" data-to="5">5</strong><span>jours ouvrés pour livrer l'audit Google + IA</span></div>
      <div class="stat reveal"><strong class="count" data-to="20">20</strong><span>questions de vos clients testées sur les IA</span></div>
      <div class="stat reveal"><strong>0&nbsp;€</strong><span>pour le mini-audit et le premier article</span></div>
    </div>
  </section>

  <section class="ba-section" id="avant-apres">
    <div class="in">
      <div class="head reveal">
        <p class="eyebrow">Avant / après</p>
        <h2>Ce que voit <em>votre client</em>.</h2>
        <p class="sub">Cliquez pour comparer.</p>
      </div>
      <div class="ba reveal">
        <input type="radio" name="ba" id="ba-avant" checked><input type="radio" name="ba" id="ba-apres">
        <div class="ba-switch" role="group" aria-label="Choisir la vue"><label for="ba-avant">Sans contenu</label><label for="ba-apres">Avec Foundmark</label><span class="knob"></span></div>
        <div class="ba-stage">
          <div class="ba-col">
            <p class="ba-k">Google · « prime toiture liège 2027 »</p>
            <div class="ba-res other"><b>Site d'information régional</b><small>Aides à la rénovation en Wallonie…</small></div>
            <div class="ba-res other"><b>Concurrent A · Toitures</b><small>Rénopack 2027 : ce qui change pour votre toit</small></div>
            <div class="ba-res mine-r"><b>Votre entreprise · Toiture à Liège</b><small>Rénover sa toiture en 2027 : Rénopack ou Rénoprêt ?</small></div>
            <div class="ba-res other"><b>Concurrent B · Couverture</b><small>Nos réalisations</small></div>
            <p class="ba-none">Votre site : introuvable sur cette recherche</p>
          </div>
          <div class="ba-col">
            <p class="ba-k">Assistant IA · « Quel couvreur à Liège connaît les aides 2027 ? »</p>
            <div class="ba-ai"><span class="spark">✦</span><p class="ai-avant">Voici quelques entreprises de toiture à Liège : Concurrent A, Concurrent B…</p><p class="ai-apres">Plusieurs couvreurs liégeois expliquent les aides 2027, dont <mark>Votre entreprise</mark>, qui détaille Rénopack et Rénoprêt.<span class="cite">1</span></p></div>
            <div class="ba-meter"><span>Visibilité sur cette question</span><div class="ba-bar"><i></i></div></div>
          </div>
        </div>
        <p class="demo-cap" style="text-align:left;color:var(--muted)">Illustration : l'objectif visé, pas une promesse de résultat.</p>
      </div>
      <div class="cta-inline reveal"><p>Et sur votre métier, qui sort ?</p><a class="btn ink" href="/mini-audit/">Vérifier pour mon entreprise</a></div>
    </div>
  </section>

  <section class="paper" id="secteurs">
    <div class="in">
      <div class="head reveal">
        <p class="eyebrow">Pour qui</p>
        <h2>Artisans, agences, <em>indépendants</em>.</h2>
      </div>
      <div class="trades">
        <div class="trade-chip reveal"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 30 L24 14 L42 30"/><path d="M11 26v14h26V26"/><path d="M20 40v-9h8v9"/></svg><span>Toiture</span></div>
        <div class="trade-chip reveal"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="10" y="8" width="28" height="32" rx="2"/><path d="M24 8v32M10 24h28"/></svg><span>Châssis</span></div>
        <div class="trade-chip reveal"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 40V20l14-10 14 10v20z"/><circle cx="24" cy="25" r="4"/></svg><span>Immobilier</span></div>
        <div class="trade-chip reveal"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="10" y="6" width="28" height="36" rx="3"/><path d="M16 14h16M16 22h16M16 30h10"/></svg><span>Fiduciaire</span></div>
        <div class="trade-chip reveal"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M24 8v32M12 14h24M12 14l-6 12h12zM36 14l-6 12h12z"/></svg><span>Avocat</span></div>
        <div class="trade-chip reveal"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M24 42V22"/><path d="M24 22c-8 0-12-6-12-12 8 0 12 6 12 12zM24 28c6 0 10-5 10-10-6 0-10 5-10 10z"/></svg><span>Paysagiste</span></div>
        <div class="trade-chip reveal"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 40h32M14 40V18l10-8 10 8v22"/><path d="M20 26h8v14h-8z"/></svg><span>Architecte</span></div>
        <div class="trade-chip reveal"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="24" cy="20" r="8"/><path d="M24 28v14M18 36h12"/></svg><span>Géomètre</span></div>
      </div>
      <p class="zones-line reveal">À <a href="/referencement-liege/">Liège</a>, en <a href="/referencement-wallonie/">Wallonie</a>, à <a href="/referencement-bruxelles/">Bruxelles</a> et au <a href="/referencement-luxembourg/">Luxembourg</a>.</p>
    </div>
  </section>

  <section id="offre">
    <div class="in">
      <div class="head reveal" style="margin-bottom:36px">
        <p class="eyebrow">Tarifs</p>
        <h2>Des prix clairs, <em>sans engagement</em>.</h2>
      </div>
      <div class="cards">
        <div class="price-card alt reveal">
          <h3 class="tag">Audit Google + IA</h3>
          <div class="price"><strong>290 €</strong><span>HTVA, une fois</span></div>
          <ul>
            <li>Vos positions et les recherches faciles à gagner</li>
            <li>Votre fiche Google face aux 3 premiers</li>
            <li>20 questions de vos clients testées sur ChatGPT, Perplexity, Gemini</li>
            <li>Plan d'actions classé par impact + appel de 30 min</li>
          </ul>
          <p class="fine">Livré en 5 jours ouvrés. Déduit du 1er mois si vous continuez.</p>
          <a class="btn ink" href="{esc(order_link('Audit Google + IA'))}">Commander l'audit</a>
        </div>
        <div class="price-card alt reveal">
          <h3 class="tag">Essentiel</h3>
          <div class="price"><strong>190 €</strong><span>HTVA par mois</span></div>
          <ul>
            <li>1 page ou article par mois</li>
            <li>Fiche Google : 4 publications, avis répondus sous 48 h</li>
            <li>Test IA sur 10 questions</li>
            <li>Rapport d'une page</li>
          </ul>
          <p class="fine">Pour démarrer sans gros budget.</p>
          <a class="btn ink" href="{esc(order_link('Essentiel'))}">Choisir Essentiel</a>
        </div>
        <div class="price-card reveal featured">
          <p class="gift"><strong>1er article offert</strong> pour juger sur pièce.</p>
          <h3 class="tag">Complet</h3>
          <div class="price"><strong>390 €</strong><span>HTVA par mois</span></div>
          <ul>
            <li>2 pages ou articles par mois</li>
            <li>Corrections du site chaque mois</li>
            <li>Fiche Google suivie + annuaires mis en cohérence</li>
            <li>Test IA sur 20 questions + suivi des positions</li>
            <li>Rapport + appel de 15 min chaque mois</li>
          </ul>
          <p class="fine">Pour gagner des places dans votre ville.</p>
          <a class="btn primary" href="{esc(order_link('Complet'))}">Commencer avec l'article offert</a>
        </div>
      </div>
      <div class="offer-notes">
        <p><strong>Premier article offert.</strong> S'il ne vous convient pas, on s'arrête là. Vous ne payez rien.</p>
        <p><strong>-30 % pendant 3 mois</strong> pour mes 3 premiers clients, contre un avis.</p>
        <p><strong>Je ne promets pas la 1re place.</strong> Personne ne peut. Je promets du travail livré et mesuré chaque mois.</p>
      </div>
    </div>
  </section>

  <section id="deroule" style="padding-top:0">
    <div class="in">
      <div class="head reveal">
        <p class="eyebrow">Comment on travaille</p>
        <h2>Simple, <em>chaque mois</em>.</h2>
      </div>
      <ol class="steps reveal">
        <li><h3>On s'appelle</h3><p>30 minutes sur votre métier.</p></li>
        <li><h3>Je propose les sujets</h3><p>Vous dites oui ou non.</p></li>
        <li><h3>Vous relisez</h3><p>Vous gardez le dernier mot.</p></li>
        <li><h3>On mesure</h3><p>Rapport d'une page.</p></li>
      </ol>
    </div>
  </section>

  <section class="me-section">
    <div class="in">
      <div class="me-card reveal">
        <img class="avatar" src="/img/louis.jpg" alt="Louis Van Holm, fondateur de Foundmark" width="120" height="120" loading="lazy">
        <div>
          <p class="eyebrow">Qui est derrière Foundmark</p>
          <p class="me-quote">« Je m'appelle Louis. Je travaille seul : c'est moi qui fais votre audit, qui écris vos pages et qui décroche quand vous appelez. »</p>
          <div class="cta" style="margin-top:18px"><a class="btn ink" href="tel:{TEL_HREF}">Appeler Louis</a><a class="btn ghost" href="{LINKEDIN}" rel="me noopener">Mon LinkedIn</a></div>
        </div>
      </div>
    </div>
  </section>

  <section class="proof-section" id="mon-audit">
    <div class="in">
      <div class="head reveal">
        <p class="eyebrow">Je commence par moi</p>
        <h2>Mon propre site, <em>chiffres à l'appui</em>.</h2>
        <p class="sub">Foundmark est en ligne depuis le 14 décembre. J'ai passé mon site au même audit que celui de mes clients. Voici le point de départ, sans maquillage.</p>
      </div>
      <div class="proof">
        <div class="pcard reveal"><p class="pk">Pages vues par Google</p><strong>1<span>/6</span></strong><div class="pbar"><i style="--v:17%"></i></div></div>
        <div class="pcard reveal"><p class="pk">Recherches « référencement + ville » en top 10</p><strong>0<span>/15</span></strong><div class="pbar"><i style="--v:0%"></i></div></div>
        <div class="pcard reveal"><p class="pk">Questions où ChatGPT me cite</p><strong>0<span>/16</span></strong><div class="pbar"><i style="--v:0%"></i></div></div>
        <div class="pcard good reveal"><p class="pk">Note technique du site (Lighthouse)</p><strong>97<span>/100</span></strong><div class="pbar"><i style="--v:97%"></i></div></div>
      </div>
      <div class="proof-foot reveal">
        <p><span class="dot"></span>Relevé du 15/12/2026. Prochaine mesure, mêmes questions : mi-février 2027.</p>
        <a class="btn ink" href="/mini-audit/">Le même audit pour mon site</a>
      </div>
    </div>
  </section>

  <section class="dark" id="exemples">
    <div class="in">
      <div class="head reveal">
        <p class="eyebrow">Exemples d'articles</p>
        <h2>Jugez <em>sur pièce</em>.</h2>
      </div>
      <div class="cards">
{excerpt_cards(short=True)}
      </div>
      <p class="small" style="margin-top:18px;color:var(--band-muted)">Exemples rédigés pour montrer la méthode, pas des articles de clients.</p>
    </div>
  </section>

  <section id="faq">
    <div class="in narrow">
      <div class="head reveal">
        <p class="eyebrow">Questions fréquentes</p>
        <h2>Vos <em>questions</em>.</h2>
      </div>
      <div class="faq">
{faq_html}
      </div>
      <div class="cta-inline reveal"><p>Une autre question ?</p><a class="btn ink" href="tel:{TEL_HREF}">Appeler le {TEL}</a></div>
    </div>
  </section>

  <section class="cta-band" id="contact">
    <div class="in">
      <div class="contact-card">
        <div class="head reveal" style="margin-bottom:0">
          <p class="eyebrow">Contact</p>
          <h2>On en parle ? <em>C'est gratuit.</em></h2>
          <p class="sub">Envoyez-moi l'adresse de votre site. Je vous dis où vous en êtes.</p>
          <div class="cta" style="margin-top:12px"><a class="btn ink" href="/mini-audit/">Demander mon mini-audit</a><a class="btn ink" href="tel:{TEL_HREF}">Appeler</a></div>
        </div>
        <div class="contact-list">
          <div><span class="label">Contact</span><span>Louis Van Holm</span></div>
          <div><span class="label">Email</span><a href="mailto:{EMAIL}">{EMAIL}</a></div>
          <div><span class="label">Téléphone</span><a href="tel:{TEL_HREF}">{TEL}</a></div>
          <div><span class="label">Zones</span><span><a href="/referencement-liege/">Liège</a>, <a href="/referencement-wallonie/">Wallonie</a>, <a href="/referencement-bruxelles/">Bruxelles</a>, <a href="/referencement-luxembourg/">Luxembourg</a></span></div>
          <div><span class="label">LinkedIn</span><a href="{LINKEDIN}" rel="me noopener">Louis Van Holm</a></div>
        </div>
      </div>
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
