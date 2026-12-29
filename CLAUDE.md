# Catalogue REGAL & MAXWELL (GitHub Pages)

- `products.json` : un produit par ligne. Le site lit ce fichier, donc le nom, les caractéristiques et la fiche technique s'y mettent à jour seuls.
- Après TOUT changement d'un produit qui a une `fiche` (désignation `name`, `ref`, `brand`, `specs`, `fiche`, photo), lancer `python3 outils/fiches/generer_pdf.py` avant de publier : il refait les PDF concernés et met à jour le champ `pdf`. Relire les PDF refaits (une seule page A4, français et arabe).
- Changer une désignation : corriger `name.fr` ET `name.ar`. Elle est aussi écrite dans l'image de l'affiche (`img/<id>.jpg` et `<id>-s.jpg`), qui ne change pas toute seule.
