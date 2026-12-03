# Bac à Sable - mode d'emploi

Le site est fabriqué à partir de fichiers Markdown par un petit script, `construire.py`.
Plus de Jekyll, plus de thème : tout est dans ce dossier `sources/`.

## Écrire un nouveau billet

1. Dans un terminal, depuis le dossier `sources` :
   `python3 nouveau.py "Titre du billet" Twine`
   (catégories : Twine, Jekyll, Photo, Divers). Un fichier est créé dans `contenu/billets/`.
2. Ouvrez-le, écrivez votre texte en Markdown, enregistrez.
3. Fabriquez le site : `python3 construire.py`
4. Regardez le résultat sur votre ordinateur :
   `cd ..` puis `python3 -m http.server 8000`, et ouvrez http://localhost:8000
5. Si c'est bon, envoyez sur GitHub : `git add -A`, `git commit -m "Nouveau billet"`, `git push`.
   GitHub Pages met le site en ligne en une minute ou deux.

## Supprimer ou cacher une page

1. Supprimez son fichier dans `contenu/` : `billets/` pour un billet, `pages/` pour une page
   (À propos, Contact…), `photos/` pour une photo zoomable.
2. Lancez `python3 construire.py` : la page HTML correspondante est effacée toute seule et
   disparaît des listes, des archives et du flux RSS.
3. Envoyez sur GitHub : `git add -A`, `git commit -m "Page supprimée"`, `git push`.

Pour cacher un billet sans le supprimer, ajoutez `brouillon: oui` dans son en-tête
(retirez la ligne pour le remettre en ligne).

Après une suppression, vérifiez :

* **le menu** : retirez la ligne de la page dans `contenu/menu.md` ou `contenu/lateral/`, sinon le
  lien mènera à une page introuvable ;
* **les liens dans les autres billets** : le script signale tout lien cassé au moment de la fabrication ;
* **les anciennes adresses** : pour renvoyer les visiteurs vers une autre page, ajoutez une ligne
  dans `contenu/redirections.txt`, par exemple
  `/twine/ancien-billet/ -> /categories/twine/`.

## Où est quoi ?

| Je veux changer…                       | Fichier                                   |
|----------------------------------------|-------------------------------------------|
| un billet                              | `contenu/billets/AAAA-MM-JJ-titre.md`     |
| une page (À propos, Contact, Aventures)| `contenu/pages/`                          |
| le titre, la bio, les liens sociaux    | `contenu/reglages.txt`                    |
| le menu du haut                        | `contenu/menu.md`                         |
| les menus de gauche (références…)      | `contenu/lateral/`                        |
| une photo zoomable                     | `contenu/photos/`                         |
| les couleurs, les polices              | `../assets/css/style.css`                 |
| la structure commune des pages         | `modeles/base.html`                       |

## L'en-tête d'un billet

    ---
    titre: Le titre du billet
    date: 2026-12-03 10:30
    categories: Twine
    resume: Une phrase de résumé, affichée dans le bandeau et sur la page d'accueil.
    ---

Options facultatives : `brouillon: oui` (le billet n'est pas publié), `couleur: photo`
(couleur du bandeau : photo, twine, jekyll, divers), `lateral: jekyll` (menu de gauche).

## Astuces Markdown

* Une image seule sur sa ligne devient une figure légendée : `![Légende](/assets/images/x.jpg)`
* `[TOC]` sur une ligne affiche un sommaire automatique.
* Un encadré : écrire un paragraphe puis, sur la ligne suivante, `{: .notice}`
  (variantes : `.notice--info`, `.notice--success`, `.notice--warning`, `.notice--danger`).
* Lien qui s'ouvre dans un nouvel onglet : `[texte](https://...){:target="_blank"}`

## Installation (une seule fois)

Il faut Python 3 et une bibliothèque : `pip install markdown`
(sous Linux Mint : `sudo apt install python3-markdown` fonctionne aussi).
