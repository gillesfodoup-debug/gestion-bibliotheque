# Gestion de Bibliotheque

Systeme complet de gestion de livres et d'utilisateurs en Python, realise
dans le cadre du MSc CGE a ECE Paris : programmation orientee objet,
structures de donnees, gestion des emprunts et des retours.

## Fonctionnalites

- **Catalogue** : ajout de livres avec un nombre de copies disponibles,
  identifies par ISBN.
- **Membres** : inscription avec un type d'adhesion (`STUDENT`, `STAFF`,
  `GUEST`), chacun ayant un quota d'emprunts simultanes different (3, 5, 1).
- **Emprunts** : verification de la disponibilite du livre et du quota du
  membre avant d'autoriser un emprunt ; date d'echeance calculee
  automatiquement (14 jours).
- **Retours** : liberation de la copie du livre, calcul automatique d'une
  penalite de retard (0,20 par jour de retard).
- **Rapports** : liste des livres disponibles, liste des emprunts en retard
  avec penalite associee.
- **Gestion d'erreurs** : exceptions dediees (`BookNotAvailableError`,
  `BorrowLimitExceededError`, `BookNotBorrowedError`) pour chaque regle
  metier violee.

## Structure du code

- `library.py` — modele de donnees (`Book`, `Member`, `Loan`) et la classe
  `Library` qui orchestre le catalogue et applique les regles metier.
- `demo.py` — script de demonstration qui exerce l'ensemble des
  fonctionnalites (emprunt normal, quota depasse, livre indisponible,
  retour en retard avec penalite, retour d'un livre jamais emprunte,
  rapport des retards).

## Utilisation

```bash
python3 demo.py
```

Aucune dependance externe : uniquement la bibliotheque standard Python
(`dataclasses`, `enum`, `datetime`).

## Stack technique

Python 3 (bibliotheque standard uniquement).
