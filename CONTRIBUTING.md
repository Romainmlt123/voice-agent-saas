# Voice Agent SaaS - Contributing Guide

Merci de votre intérêt pour contribuer au projet Voice Agent SaaS !

## 🚀 Quick Start

1. Fork le repo
2. Clone votre fork
3. Créer une branche feature: `git checkout -b feature/ma-nouvelle-fonctionnalite`
4. Commit vos changements: `git commit -m 'feat: ajout nouvelle fonctionnalité'`
5. Push vers la branche: `git push origin feature/ma-nouvelle-fonctionnalite`
6. Ouvrir une Pull Request

## 📝 Conventions de Code

### Format de commit

Nous utilisons les [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` - Nouvelle fonctionnalité
- `fix:` - Correction de bug
- `docs:` - Documentation uniquement
- `style:` - Formatage, point-virgules manquants, etc.
- `refactor:` - Refactoring de code
- `test:` - Ajout de tests
- `chore:` - Maintenance, deps, etc.

### Style Python

- Suivre PEP 8
- Utiliser Black pour le formatage (line-length=100)
- Utiliser Ruff pour le linting
- Type hints obligatoires pour les fonctions publiques

### Tests

- Tous les nouveaux features doivent avoir des tests
- Coverage minimum: 80%
- Lancer les tests: `pytest`

## 🔍 Pull Request Process

1. Mettre à jour le README.md si nécessaire
2. Mettre à jour les tests
3. S'assurer que les tests passent
4. Demander une review

## 📞 Questions ?

Ouvrir une issue sur GitHub.
