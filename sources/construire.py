#!/usr/bin/env python3
"""
construire.py - fabrique le site "Bac à Sable" à partir de fichiers Markdown.

Usage (depuis le dossier "sources") :
    python3 construire.py

Les pages HTML sont écrites à la racine du dépôt (le dossier parent de "sources").
Seule dépendance : la bibliothèque Python "markdown"  ->  pip install markdown
"""
import datetime
import html
import re
import sys
from pathlib import Path

try:
    import markdown
except ImportError:
    sys.exit('Il manque la bibliothèque "markdown". Installez-la avec :  pip install markdown')

SOURCES = Path(__file__).resolve().parent
RACINE = SOURCES.parent                      # là où GitHub Pages lit le site
CONTENU = SOURCES / 'contenu'
MODELES = SOURCES / 'modeles'
MANIFESTE = SOURCES / '.fichiers-generes.txt'

# Couleur du bandeau d'un billet selon sa catégorie (peut être remplacée par "couleur:" dans le billet)
COULEURS = {'photo': '#266226', 'twine': '#666626', 'jekyll': '#26378c', 'divers': '#262662'}
COULEUR_DEFAUT = '#4b5258'
# Menu latéral utilisé par défaut selon la catégorie
LATERAL_PAR_CATEGORIE = {'photo': 'photo', 'twine': 'twine', 'jekyll': 'jekyll'}


# ----------------------------------------------------------------------------
# Lecture des fichiers
# ----------------------------------------------------------------------------
def lire(chemin):
    """Renvoie (réglages, texte) d'un fichier Markdown. L'en-tête est entre deux lignes '---'."""
    texte = chemin.read_text(encoding='utf-8')
    m = re.match(r'---[ \t]*\n(.*?)\n---[ \t]*\n?(.*)\Z', texte, re.S)
    if not m:
        return {}, texte
    meta = {}
    for ligne in m.group(1).splitlines():
        if ligne.strip() and not ligne.lstrip().startswith('#') and ':' in ligne:
            cle, _, valeur = ligne.partition(':')
            meta[cle.strip()] = valeur.strip()
    return meta, m.group(2)


def lire_reglages(chemin):
    reglages = {}
    for ligne in chemin.read_text(encoding='utf-8').splitlines():
        if ligne.strip() and not ligne.startswith('#') and ':' in ligne:
            cle, _, valeur = ligne.partition(':')
            reglages[cle.strip()] = valeur.strip()
    return reglages


def lire_liens(chemin):
    """Lit une liste '- [titre](adresse)', éventuellement groupée par '## Titre'. -> [(groupe, [(titre, url)])]"""
    groupes, courant = [], None
    for ligne in chemin.read_text(encoding='utf-8').splitlines():
        ligne = ligne.strip()
        if ligne.startswith('## '):
            courant = (ligne[3:].strip(), [])
            groupes.append(courant)
        m = re.match(r'-\s*\[(.*?)\]\((.*?)\)', ligne)
        if m:
            if courant is None:
                courant = ('', [])
                groupes.append(courant)
            courant[1].append((m.group(1), m.group(2)))
    return groupes


# ----------------------------------------------------------------------------
# Markdown -> HTML
# ----------------------------------------------------------------------------
def identifiant(valeur, separateur):
    """Identifiant des titres (pour les liens internes) : garde les accents, comme avant."""
    valeur = re.sub(r'[^\w\s-]', '', valeur.lower()).strip()
    return re.sub(r'[\s-]+', separateur, valeur)


def convertir(texte):
    md = markdown.Markdown(
        extensions=['fenced_code', 'tables', 'attr_list', 'def_list', 'footnotes', 'md_in_html',
                    'toc', 'smarty', 'sane_lists'],
        extension_configs={
            'toc': {'title': 'Sur cette page', 'toc_depth': '2-3', 'slugify': identifiant},
            'footnotes': {'BACKLINK_TITLE': 'Retour à la note %d'},
        })
    sortie = md.convert(texte)
    # Une image seule dans un paragraphe devient une figure légendée (la légende = le texte alternatif)
    sortie = re.sub(r'<p>(<img [^>]*?alt="([^"]*)"[^>]*?/?>)</p>',
                    lambda m: '<figure>%s<figcaption>%s</figcaption></figure>' % (m.group(1), m.group(2))
                    if 'class=' not in m.group(1) and m.group(2) else m.group(0), sortie)
    return sortie


def en_ligne(texte):
    """Markdown 'en ligne' (italique, gras) sans paragraphe : pour les titres et résumés."""
    sortie = convertir(texte).strip()
    return re.sub(r'^<p>(.*)</p>$', r'\1', sortie, flags=re.S)


def sans_balises(texte):
    return html.unescape(re.sub(r'<[^>]+>', '', texte)).strip()


def esc(texte):
    return html.escape(texte, quote=True)


def temps_lecture(texte):
    mots = len(re.findall(r'\w+', re.sub(r'<[^>]+>|\(/[^)]*\)', ' ', texte)))
    par_minute = int(REGLAGES.get('mots_par_minute', 150))
    if mots < par_minute:
        return "moins d'1 minute de lecture"
    minutes = mots // par_minute
    return '%d minute%s de lecture' % (minutes, 's' if minutes > 1 else '')


def date_fr(d):
    return d.strftime('%d/%m/%Y')


def lire_date(texte):
    texte = (texte or '').strip()
    for fmt, longueur in (('%Y-%m-%d %H:%M', 16), ('%Y-%m-%d', 10)):
        try:
            return datetime.datetime.strptime(texte[:longueur], fmt)
        except ValueError:
            continue
    raise ValueError('Date illisible : %r (écrire par ex. 2017-05-11 ou 2017-05-11 10:04)' % texte)


# ----------------------------------------------------------------------------
# Les contenus
# ----------------------------------------------------------------------------
class Doc:
    """Un billet, une page ou une photo."""
    def __init__(self, genre, meta, corps, url, source):
        self.genre = genre                      # 'billet', 'page', 'categorie', 'photo'
        self.meta = meta
        self.corps = corps
        self.url = url
        self.source = source
        self.titre_html = en_ligne(meta.get('titre', ''))
        self.titre = sans_balises(self.titre_html)
        self.resume_html = en_ligne(meta['resume']) if meta.get('resume') else ''
        self.html = convertir(corps)
        self.date = lire_date(meta['date']) if meta.get('date') else None
        self.categories = [c.strip() for c in meta.get('categories', '').split(',') if c.strip()]


def slug_du_fichier(nom):
    s = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', nom)
    s = re.sub(r'\.(md|markdown)$', '', s)
    return re.sub(r'-{2,}', '-', s.replace(' ', '-')).strip('-')


def charger_contenus():
    billets, pages, categories, photos = [], [], [], []
    for f in sorted((CONTENU / 'billets').glob('*.md')):
        meta, corps = lire(f)
        if meta.get('brouillon', '').lower() in ('oui', 'true'):
            continue
        if not meta.get('date'):
            meta['date'] = f.name[:10]
        cat = [c.strip() for c in meta.get('categories', '').split(',') if c.strip()]
        if not cat:
            sys.exit('Billet sans catégorie : %s' % f.name)
        url = meta.get('adresse') or '/%s/%s/' % (cat[0].lower(), slug_du_fichier(f.name))
        billets.append(Doc('billet', meta, corps, url, f))
    billets.sort(key=lambda d: d.date, reverse=True)

    for f in sorted((CONTENU / 'pages').glob('*.md')):
        meta, corps = lire(f)
        pages.append(Doc('page', meta, corps, meta['adresse'], f))

    for f in sorted((CONTENU / 'categories').glob('*.md')):
        meta, corps = lire(f)
        d = Doc('categorie', meta, corps, '/categories/%s/' % meta['categorie'].lower(), f)
        categories.append(d)

    noms_collections = lire_reglages(CONTENU / 'photos' / 'collections.txt')
    for coll in noms_collections:
        for f in sorted((CONTENU / 'photos' / coll).glob('*.md')):
            meta, corps = lire(f)
            meta['collection'] = coll
            photos.append(Doc('photo', meta, corps, '/%s/%s/' % (coll, f.stem), f))
    return billets, pages, categories, photos, noms_collections


# ----------------------------------------------------------------------------
# Morceaux de page
# ----------------------------------------------------------------------------
def lien(url, texte, extra=''):
    ext = url.startswith('http')
    return '<a href="%s"%s%s>%s</a>' % (esc(url), ' rel="noopener"' if ext else '', extra, texte)


def bloc_menu():
    liens = lire_liens(CONTENU / 'menu.md')
    items = ''.join('<li>%s</li>' % lien(u, esc(t)) for _, groupe in liens for t, u in groupe)
    return ('<header class="menu">'
            '<input type="checkbox" id="menu-bouton" class="menu__case" aria-label="Afficher le menu">'
            '<label for="menu-bouton" class="menu__bouton"><span></span></label>'
            '<a class="menu__titre" href="/">%s</a>'
            '<nav class="menu__liens" aria-label="Menu principal"><ul>%s</ul></nav></header>'
            % (esc(REGLAGES['titre']), items))


def bloc_profil():
    r = REGLAGES
    liens = []
    if r.get('profil_lieu'):
        liens.append('<li>%s</li>' % esc(r['profil_lieu']))
    if r.get('lien_flickr'):
        liens.append('<li>%s</li>' % lien('https://www.flickr.com/' + r['lien_flickr'], 'Flickr'))
    if r.get('lien_github'):
        liens.append('<li>%s</li>' % lien('https://github.com/' + r['lien_github'], 'GitHub'))
    if r.get('lien_mastodon'):
        liens.append('<li>%s</li>' % lien(r['lien_mastodon'], 'Mastodon', ' rel="me"'))
    liens.append('<li>%s</li>' % lien('/contact/', 'Contact'))
    liens.append('<li>%s</li>' % lien('/feed.xml', 'Flux RSS'))
    return ('<div class="profil">'
            '<img class="profil__avatar" src="%s" alt="%s" width="110" height="110">'
            '<h3 class="profil__nom">%s</h3><p class="profil__bio">%s</p>'
            '<p class="profil__suivre">Nous suivre :</p><ul class="profil__liens">%s</ul></div>'
            % (esc(r['profil_avatar']), esc(r['auteur']), esc(r['profil_nom']), esc(r['profil_bio']),
               ''.join(liens)))


def bloc_lateral_nav(nom):
    chemin = CONTENU / 'lateral' / (nom + '.md')
    if not chemin.exists():
        sys.exit('Menu latéral introuvable : %s' % chemin)
    sortie = '<nav class="lateral__nav" aria-label="Navigation complémentaire">'
    for titre, liens in lire_liens(chemin):
        sortie += '<h4>%s</h4><ul>%s</ul>' % (
            esc(titre), ''.join('<li>%s</li>' % lien(u, esc(t)) for t, u in liens))
    return sortie + '</nav>'


def bandeau(titre_html, resume_html='', image='', couleur='', legende='', meta=''):
    style = ''
    if image:
        style = "background-image: linear-gradient(rgba(0,0,0,.35), rgba(0,0,0,.35)), url('%s');" % image
    elif couleur:
        style = 'background-color: %s;' % couleur
    return ('<div class="bandeau" style="%s"><div class="bandeau__texte"><h1>%s</h1>%s%s</div>%s</div>'
            % (style, titre_html,
               '<p class="bandeau__resume">%s</p>' % resume_html if resume_html else '',
               '<p class="bandeau__meta">%s</p>' % meta if meta else '',
               '<span class="bandeau__legende">%s</span>' % esc(legende) if legende else ''))


def couleur_de(doc):
    c = doc.meta.get('couleur', '')
    if c in COULEURS:
        return COULEURS[c]
    if c:
        return c
    if doc.categories:
        return COULEURS.get(doc.categories[0].lower(), COULEUR_DEFAUT)
    return COULEUR_DEFAUT


def lateral_de(doc):
    if doc.meta.get('lateral'):
        return doc.meta['lateral']
    if doc.genre == 'photo':
        return 'megapixels'
    if doc.genre == 'billet':
        return LATERAL_PAR_CATEGORIE.get(doc.categories[0].lower(), 'defaut')
    if doc.genre == 'categorie':
        return LATERAL_PAR_CATEGORIE.get(doc.meta['categorie'].lower(), 'defaut')
    return 'defaut'


def element_liste(d, avec_lecture=True):
    vignette = ''
    if d.meta.get('vignette') and (RACINE / 'assets' / 'images' / d.meta['vignette']).exists():
        vignette = '<img class="liste__vignette" src="/assets/images/%s" alt="" width="96" height="96" loading="lazy">' % esc(d.meta['vignette'])
    meta = ''
    if d.date:
        meta = '<p class="liste__meta">Le %s%s</p>' % (
            date_fr(d.date), ' - ' + temps_lecture(d.corps) if avec_lecture else '')
    return ('<article class="liste__item">%s<div><h2><a href="%s">%s</a></h2>%s%s</div></article>'
            % (vignette, esc(d.url), d.titre_html, meta,
               '<p class="liste__resume">%s</p>' % d.resume_html if d.resume_html else ''))


# ----------------------------------------------------------------------------
# Assemblage d'une page complète
# ----------------------------------------------------------------------------
def page_complete(url, titre, description, contenu, hero='', lateral='defaut', profil=False,
                  image_partage='', pleine_largeur=False, accueil=False):
    colonne = ''
    if not pleine_largeur:
        if profil:
            colonne += bloc_profil()
        if lateral and lateral != 'aucun':
            colonne += bloc_lateral_nav(lateral)
    mise = ('<div class="principal%s"><aside class="lateral">%s</aside><main id="contenu" class="contenu">%s</main></div>'
            % ('' if colonne else ' principal--seul', colonne, contenu)) if colonne else \
           '<div class="principal principal--seul"><main id="contenu" class="contenu">%s</main></div>' % contenu
    titre_complet = REGLAGES['titre'] if accueil else '%s - %s' % (titre, REGLAGES['titre'])
    modele = (MODELES / 'base.html').read_text(encoding='utf-8')
    valeurs = {
        'titre_page': esc(titre_complet),
        'description': esc(description),
        'canonique': esc(REGLAGES['url'] + url),
        'image_partage': esc(REGLAGES['url'] + (image_partage or REGLAGES['image_accueil'])),
        'menu': bloc_menu(),
        'hero': hero,
        'corps': mise,
        'annee': str(datetime.date.today().year),
        'auteur': esc(REGLAGES['auteur']),
        'titre_site': esc(REGLAGES['titre']),
        'mastodon': esc(REGLAGES.get('lien_mastodon', '#')),
        'github': esc('https://github.com/' + REGLAGES.get('lien_github', '')),
    }
    return re.sub(r'\{\{(\w+)\}\}', lambda m: valeurs[m.group(1)], modele)


def pagination(courante, total):
    def href(n):
        return '/' if n == 1 else '/page%d/' % n
    items = ['<li>%s</li>' % (lien(href(courante - 1), 'Précédent') if courante > 1
                              else '<span class="inactif">Précédent</span>')]
    for n in range(1, total + 1):
        items.append('<li>%s</li>' % ('<span class="courant">%d</span>' % n if n == courante
                                      else lien(href(n), str(n))))
    items.append('<li>%s</li>' % (lien(href(courante + 1), 'Suivant') if courante < total
                                  else '<span class="inactif">Suivant</span>'))
    return '<nav class="pagination" aria-label="Pages de billets"><ul>%s</ul></nav>' % ''.join(items)


# ----------------------------------------------------------------------------
# Fabrication
# ----------------------------------------------------------------------------
SORTIES = {}      # chemin relatif (ex: "twine/mini-monde/index.html") -> contenu


def ecrire_page(url, contenu_html):
    chemin = url.strip('/') + '/index.html' if url != '/' else 'index.html'
    SORTIES[chemin] = contenu_html


def fabriquer():
    global REGLAGES
    REGLAGES = lire_reglages(CONTENU / 'reglages.txt')
    billets, pages, categories, photos, collections = charger_contenus()

    # --- Billets -----------------------------------------------------------
    for i, b in enumerate(billets):
        plus_ancien = billets[i + 1] if i + 1 < len(billets) else None
        plus_recent = billets[i - 1] if i > 0 else None
        cats = ' '.join(lien('/categories/%s/' % c.lower(), esc(c)) for c in b.categories)
        nav = '<nav class="pagination pagination--billets">'
        nav += (lien(plus_ancien.url, 'Précédent', ' title="%s"' % esc(plus_ancien.titre)) if plus_ancien
                else '<span class="inactif">Précédent</span>')
        nav += (lien(plus_recent.url, 'Suivant', ' title="%s"' % esc(plus_recent.titre)) if plus_recent
                else '<span class="inactif">Suivant</span>')
        nav += '</nav>'
        article = ('<article class="billet"><section class="billet__texte">%s</section>'
                   '<footer class="billet__meta"><p><strong>Catégories :</strong> %s</p>'
                   '<p><strong>Mis à jour :</strong> <time datetime="%s">%s</time></p></footer>%s</article>'
                   % (b.html, cats, b.date.strftime('%Y-%m-%d'), date_fr(b.date), nav))
        hero = bandeau(b.titre_html, b.resume_html, couleur=couleur_de(b), meta=temps_lecture(b.corps))
        ecrire_page(b.url, page_complete(b.url, b.titre, sans_balises(b.resume_html), article, hero,
                                         lateral=lateral_de(b)))
        # anciennes adresses (séparées par des espaces) : on y dépose une page qui renvoie vers la nouvelle
        for ancienne in b.meta.get('anciennes_adresses', '').split():
            ecrire_page(ancienne, redirection(b.url))

    # --- Pages libres --------------------------------------------------------
    for p in pages:
        hero = bandeau(p.titre_html, p.resume_html, image=p.meta.get('bandeau', ''),
                       legende=p.meta.get('legende', ''))
        pleine = p.meta.get('pleine_largeur', '').lower() == 'oui'
        ecrire_page(p.url, page_complete(
            p.url, p.titre, sans_balises(p.resume_html), '<article class="page">%s</article>' % p.html, hero,
            lateral=p.meta.get('lateral', 'defaut'), profil=p.meta.get('profil', '') == 'oui',
            image_partage=p.meta.get('bandeau', ''), pleine_largeur=pleine))

    # --- Photos zoomables ------------------------------------------------------
    for ph in photos:
        zoom = ('<div id="zoom" class="zoom" role="img" aria-label="%s"></div>'
                '<p class="credit">Photo %s</p>'
                '<script src="/assets/js/openseadragon/openseadragon.min.js"></script>'
                '<script>OpenSeadragon({id:"zoom",prefixUrl:"/assets/js/openseadragon/images/",'
                'tileSources:"/assets/zoom/%s"});</script>'
                % (esc(ph.titre), esc(ph.meta.get('credit', '')), esc(ph.meta['zoom'])))
        article = '<article class="billet"><section class="billet__texte">%s%s</section></article>' % (zoom, ph.html)
        hero = bandeau(ph.titre_html, ph.resume_html, couleur=COULEURS['photo'])
        ecrire_page(ph.url, page_complete(ph.url, ph.titre, sans_balises(ph.resume_html), article, hero,
                                          lateral=lateral_de(ph)))

    # --- Pages de catégories -----------------------------------------------
    for c in categories:
        nom = c.meta['categorie']
        liste = ''.join(element_liste(b) for b in billets if nom in b.categories)
        hero = bandeau(c.titre_html, c.resume_html, image=c.meta.get('bandeau', ''))
        ecrire_page(c.url, page_complete(c.url, c.titre, sans_balises(c.resume_html),
                                         c.html + '<div class="liste">%s</div>' % liste, hero,
                                         lateral=lateral_de(c), image_partage=c.meta.get('bandeau', '')))

    # --- Archives par année ------------------------------------------------
    corps, annee = '', None
    for b in billets:
        if b.date.year != annee:
            annee = b.date.year
            corps += '<h2 class="liste__groupe" id="%d">%d</h2>' % (annee, annee)
        corps += element_liste(b)
    ecrire_page('/year/', page_complete(
        '/year/', 'Billets par années', 'Tous les billets, classés par année de publication.',
        '<div class="liste">%s</div>' % corps,
        bandeau('Billets par années', 'Tous les billets du <em>Bac à Sable</em>, classés par année de publication.',
                couleur=COULEUR_DEFAUT)))

    # --- Archives par catégories ----------------------------------------------
    noms = []
    for b in billets:
        for c in b.categories:
            if c not in noms:
                noms.append(c)
    corps = ''
    for nom in sorted(noms):
        corps += '<h2 class="liste__groupe" id="%s">%s</h2>' % (esc(nom.lower()), esc(nom))
        corps += ''.join(element_liste(b) for b in billets if nom in b.categories)
    ecrire_page('/categories/', page_complete(
        '/categories/', 'Billets par catégories', 'Tous les billets, classés par catégorie.',
        '<div class="liste">%s</div>' % corps,
        bandeau('Billets par catégories', 'Tous les billets du <em>Bac à Sable</em>, classés par catégorie.',
                couleur=COULEUR_DEFAUT)))

    # --- Mégapixels (collections de photos zoomables) --------------------------
    corps = ''
    for coll, nom in collections.items():
        corps += '<h2 class="liste__groupe" id="%s">%s</h2>' % (esc(coll), esc(nom))
        corps += ''.join(element_liste(p, avec_lecture=False) for p in photos if p.meta['collection'] == coll)
    ecrire_page('/collection-archive/', page_complete(
        '/collection-archive/', 'Mégapixels', 'Explorez des images haute définition zoomables.',
        '<div class="liste">%s</div>' % corps,
        bandeau('Mégapixels', 'Explorez des images haute définition zoomables.', image='/assets/images/bandeau_pucerons.jpg'),
        lateral='megapixels', image_partage='/assets/images/bandeau_pucerons.jpg'))

    # --- Accueil et pagination --------------------------------------------------
    par_page = int(REGLAGES.get('billets_par_page', 7))
    total = max(1, -(-len(billets) // par_page))
    for n in range(1, total + 1):
        lot = billets[(n - 1) * par_page:n * par_page]
        corps = ('<h3 class="liste__groupe">Billets récents</h3><div class="liste">%s</div>%s'
                 % (''.join(element_liste(b) for b in lot), pagination(n, total)))
        url = '/' if n == 1 else '/page%d/' % n
        hero = bandeau(esc(REGLAGES['titre']) if n == 1 else '%s - page %d' % (esc(REGLAGES['titre']), n),
                       en_ligne(REGLAGES['accroche']), image=REGLAGES['image_accueil'],
                       legende=REGLAGES.get('legende_accueil', ''))
        ecrire_page(url, page_complete(url, REGLAGES['titre'], REGLAGES['description'].replace('*', ''),
                                       corps, hero, profil=True, accueil=(n == 1)))

    # --- Redirections d'anciennes adresses ---------------------------------------
    fichier = CONTENU / 'redirections.txt'
    if fichier.exists():
        for ligne in fichier.read_text(encoding='utf-8').splitlines():
            if '->' in ligne and not ligne.startswith('#'):
                ancienne, _, nouvelle = ligne.partition('->')
                ecrire_page(ancienne.strip(), redirection(nouvelle.strip()))

    # --- Flux RSS, plan du site, page 404 ---------------------------------------
    SORTIES['feed.xml'] = flux(billets)
    SORTIES['sitemap.xml'] = plan_du_site(billets, pages, categories, photos)
    SORTIES['404.html'] = page_complete(
        '/404.html', 'Page introuvable', 'Page introuvable',
        '<article class="page"><p>Cette page n\'existe pas (ou plus). Retournez à '
        '<a href="/">l\'accueil</a> ou consultez les <a href="/year/">archives</a>.</p></article>',
        bandeau('Page introuvable', couleur=COULEUR_DEFAUT))
    verifier_liens()


def redirection(vers):
    return ('<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Redirection</title>'
            '<link rel="canonical" href="%s%s"><meta http-equiv="refresh" content="0; url=%s">'
            '</head><body><p>Cette page a déménagé : <a href="%s">cliquez ici</a>.</p></body></html>'
            % (esc(REGLAGES['url']), esc(vers), esc(vers), esc(vers)))


def absolu(fragment):
    return re.sub(r'(href|src)="/(?!/)', lambda m: '%s="%s/' % (m.group(1), REGLAGES['url']), fragment)


def flux(billets):
    maintenant = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    sortie = ['<?xml version="1.0" encoding="utf-8"?>',
              '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="fr">',
              '<title>%s</title>' % esc(REGLAGES['titre']),
              '<link href="%s/feed.xml" rel="self" type="application/atom+xml"/>' % REGLAGES['url'],
              '<link href="%s/" rel="alternate" type="text/html"/>' % REGLAGES['url'],
              '<id>%s/</id>' % REGLAGES['url'], '<updated>%s</updated>' % maintenant,
              '<author><name>%s</name></author>' % esc(REGLAGES['auteur'])]
    for b in billets[:20]:
        sortie.append(
            '<entry><title>%s</title><link href="%s%s" rel="alternate" type="text/html"/><id>%s%s</id>'
            '<published>%s</published><updated>%s</updated><summary>%s</summary>'
            '<content type="html">%s</content></entry>'
            % (esc(b.titre), REGLAGES['url'], b.url, REGLAGES['url'], b.url,
               b.date.strftime('%Y-%m-%dT%H:%M:%S+01:00'), b.date.strftime('%Y-%m-%dT%H:%M:%S+01:00'),
               esc(sans_balises(b.resume_html)), esc(absolu(b.html))))
    sortie.append('</feed>')
    return '\n'.join(sortie)


def plan_du_site(billets, pages, categories, photos):
    urls = ['/'] + [d.url for d in billets + pages + categories + photos] + ['/year/', '/categories/', '/collection-archive/']
    lignes = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    lignes += ['<url><loc>%s%s</loc></url>' % (REGLAGES['url'], u) for u in urls]
    lignes.append('</urlset>')
    return '\n'.join(lignes)


def verifier_liens():
    """Signale les liens internes cassés (vers une page ou un fichier qui n'existe pas)."""
    pages_existantes = {c.replace('index.html', '').rstrip('/') for c in SORTIES}
    problemes = set()
    for chemin, contenu in SORTIES.items():
        if not chemin.endswith('.html'):
            continue
        for cible in re.findall(r'(?:href|src)="(/[^"#?]*)', contenu):
            if cible.startswith('//'):
                continue
            nettoyee = cible.rstrip('/')
            if any(cible.startswith(e) for e in REGLAGES.get('projets_externes', '').split()):
                continue
            if nettoyee.lstrip('/') in pages_existantes or nettoyee == '' or (RACINE / cible.lstrip('/')).exists():
                continue
            if nettoyee.lstrip('/') + '.html' in SORTIES or (SOURCES / 'statique' / cible.lstrip('/')).exists():
                continue
            problemes.add((chemin, cible))
    for chemin, cible in sorted(problemes):
        print('  attention : lien interne introuvable dans %s -> %s' % (chemin, cible))
    return problemes


def ecrire_sur_disque():
    # 1. on efface ce que la fabrication précédente avait produit
    if MANIFESTE.exists():
        for ligne in MANIFESTE.read_text(encoding='utf-8').splitlines():
            ancien = (RACINE / ligne).resolve()
            if ligne and RACINE.resolve() in ancien.parents and ancien.is_file():
                ancien.unlink()
                parent = ancien.parent
                while parent != RACINE.resolve() and not any(parent.iterdir()):
                    parent.rmdir()
                    parent = parent.parent
    # 2. on écrit les nouveaux fichiers
    for chemin, contenu in SORTIES.items():
        cible = RACINE / chemin
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(contenu, encoding='utf-8')
    MANIFESTE.write_text('\n'.join(sorted(SORTIES)) + '\n', encoding='utf-8')


if __name__ == '__main__':
    fabriquer()
    ecrire_sur_disque()
    print('Site fabriqué : %d fichiers écrits dans %s' % (len(SORTIES), RACINE))
