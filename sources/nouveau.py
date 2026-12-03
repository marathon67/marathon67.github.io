#!/usr/bin/env python3
"""
nouveau.py - crée un nouveau billet prêt à remplir.

Usage :   python3 nouveau.py "Titre du billet" Categorie
Exemple : python3 nouveau.py "Assemblée générale 2026" Divers
Catégories existantes : Twine, Jekyll, Photo, Divers
"""
import datetime
import re
import sys
import unicodedata
from pathlib import Path

if len(sys.argv) < 3:
    sys.exit(__doc__)
titre, categorie = sys.argv[1], sys.argv[2]
maintenant = datetime.datetime.now()
slug = unicodedata.normalize('NFD', titre.lower())
slug = ''.join(c for c in slug if unicodedata.category(c) != 'Mn')
slug = re.sub(r'[^a-z0-9]+', '-', slug).strip('-')
chemin = Path(__file__).resolve().parent / 'contenu' / 'billets' / ('%s-%s.md' % (maintenant.strftime('%Y-%m-%d'), slug))
if chemin.exists():
    sys.exit('Ce billet existe déjà : %s' % chemin)
chemin.write_text('''---
titre: %s
date: %s
categories: %s
resume: Une phrase qui résume le billet.
---

Écrivez votre billet ici, en Markdown.

## Un intertitre

Un paragraphe avec du *texte en italique*, du **gras** et un [lien](https://exemple.org).

![Légende de l'image](/assets/images/mon-image.jpg)
''' % (titre, maintenant.strftime('%Y-%m-%d %H:%M'), categorie), encoding='utf-8')
print('Billet créé :', chemin)
print('Ouvrez-le, écrivez, puis lancez :  python3 construire.py')
