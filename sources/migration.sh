#!/bin/sh
# migration.sh - à lancer UNE SEULE FOIS, depuis la racine du dépôt, après avoir copié le nouveau site dessus.
# Retire les anciens fichiers Jekyll / Minimal Mistakes devenus inutiles (ils restent dans l'historique Git).
set -e
cd "$(dirname "$0")/.."
for f in _b-archi _b-macros _b-panos _config.yml _data _includes _layouts _pages _posts _sass \
         Gemfile Gemfile.lock archive.html categories/divers.md categories/jekyll.md categories/photo.md \
         categories/twine.md assets/css/main.scss assets/css/zoom.css assets/fonts assets/js/_main.js \
         assets/js/main.min.js assets/js/plugins assets/js/vendor; do
  if [ -e "$f" ]; then git rm -r -q --ignore-unmatch "$f" 2>/dev/null || rm -rf "$f"; echo "retiré : $f"; fi
done
echo "Terminé. Vérifiez avec 'git status', puis : git add -A && git commit -m 'Site sans Jekyll' && git push"
