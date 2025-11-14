#!/bin/bash

###############################################################################
# Script d'initialisation Git et GitHub pour Voice Agent SaaS
# Crée le repo local, les branches main et dev, et push sur GitHub
###############################################################################

set -e

echo "🚀 Initialisation du repository Git pour Voice Agent SaaS"
echo ""

# Vérifier si on est dans le bon répertoire
if [ ! -f "README.md" ]; then
    echo "❌ Erreur: README.md non trouvé. Êtes-vous dans le bon répertoire ?"
    exit 1
fi

# Vérifier si Git est installé
if ! command -v git &> /dev/null; then
    echo "❌ Git n'est pas installé. Installez-le d'abord."
    exit 1
fi

# Vérifier si GitHub CLI est installé (optionnel mais recommandé)
if command -v gh &> /dev/null; then
    HAS_GH_CLI=true
    echo "✅ GitHub CLI détecté"
else
    HAS_GH_CLI=false
    echo "ℹ️  GitHub CLI non détecté (installez avec: brew install gh)"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 Configuration du repository"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Demander le nom d'utilisateur GitHub
read -p "👤 Votre nom d'utilisateur GitHub: " GITHUB_USERNAME
read -p "📧 Votre email GitHub: " GITHUB_EMAIL
read -p "📦 Nom du repository (défaut: voice-agent-saas): " REPO_NAME
REPO_NAME=${REPO_NAME:-voice-agent-saas}

echo ""
echo "Configuration:"
echo "  - Username: $GITHUB_USERNAME"
echo "  - Email: $GITHUB_EMAIL"
echo "  - Repository: $REPO_NAME"
echo ""
read -p "✅ Confirmer ? (y/n): " CONFIRM

if [ "$CONFIRM" != "y" ]; then
    echo "❌ Annulé"
    exit 0
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔧 Initialisation Git local"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Initialiser Git si pas déjà fait
if [ ! -d ".git" ]; then
    echo "📦 Initialisation du repository Git..."
    git init
    git config user.name "$GITHUB_USERNAME"
    git config user.email "$GITHUB_EMAIL"
    echo "✅ Repository Git initialisé"
else
    echo "ℹ️  Repository Git déjà initialisé"
    git config user.name "$GITHUB_USERNAME"
    git config user.email "$GITHUB_EMAIL"
fi

echo ""
echo "📝 Configuration Git..."
git config --local init.defaultBranch main
git config --local core.autocrlf input

echo ""
echo "➕ Ajout des fichiers au staging..."
git add .

echo ""
echo "💾 Premier commit..."
git commit -m "feat: initial commit - Voice Agent SaaS MVP

🎙️ Voice Agent SaaS - Backend complet
- FastAPI backend avec routes admin, twilio, health
- Intégration Mistral AI (LLM)
- Intégration ElevenLabs (TTS)
- Pipeline vocal Pipecat
- Base de données PostgreSQL (Supabase)
- Tests unitaires (pytest)
- CI/CD GitHub Actions
- Docker + Cloud Run ready
- Documentation complète

✨ Hackathon Station F 2025
" || echo "ℹ️  Commit déjà effectué ou pas de changements"

echo ""
echo "🌿 Création de la branche dev..."
git branch dev || echo "ℹ️  Branche dev déjà existante"

echo ""
echo "✅ Branches créées:"
git branch -a

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🌐 Création du repository GitHub"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ "$HAS_GH_CLI" = true ]; then
    # Utiliser GitHub CLI pour créer le repo
    echo "🔐 Vérification de l'authentification GitHub..."
    
    if gh auth status &> /dev/null; then
        echo "✅ Authentifié sur GitHub"
        
        echo ""
        echo "📦 Création du repository public sur GitHub..."
        gh repo create "$REPO_NAME" \
            --public \
            --source=. \
            --description "🎙️ Voice Agent SaaS - AI-powered voice agent for businesses | Mistral + ElevenLabs + Google Cloud | Station F Hackathon 2025" \
            --remote=origin \
            || echo "ℹ️  Repository peut-être déjà existant"
        
        echo ""
        echo "📤 Push de la branche main..."
        git push -u origin main || echo "⚠️  Erreur lors du push"
        
        echo ""
        echo "📤 Push de la branche dev..."
        git push -u origin dev || echo "⚠️  Erreur lors du push"
        
        echo ""
        echo "✅ Repository créé avec succès !"
        echo ""
        echo "🔗 URL du repository:"
        gh repo view --web || echo "   https://github.com/$GITHUB_USERNAME/$REPO_NAME"
        
    else
        echo "⚠️  Non authentifié sur GitHub CLI"
        echo "💡 Authentifiez-vous avec: gh auth login"
        echo ""
        echo "📝 Ou créez le repository manuellement:"
        echo "   1. Aller sur https://github.com/new"
        echo "   2. Nom du repository: $REPO_NAME"
        echo "   3. Visibilité: Public"
        echo "   4. Ne pas initialiser avec README"
        echo ""
        echo "   Puis exécutez:"
        echo "   git remote add origin https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"
        echo "   git push -u origin main"
        echo "   git push -u origin dev"
    fi
else
    # Instructions manuelles
    echo "📋 Instructions pour créer le repository manuellement:"
    echo ""
    echo "1️⃣  Créer le repository sur GitHub:"
    echo "   - Aller sur: https://github.com/new"
    echo "   - Repository name: $REPO_NAME"
    echo "   - Description: Voice Agent SaaS - AI voice agent | Station F Hackathon"
    echo "   - Visibilité: ✅ Public"
    echo "   - ❌ Ne PAS initialiser avec README, .gitignore ou license"
    echo "   - Cliquer sur 'Create repository'"
    echo ""
    echo "2️⃣  Puis exécutez ces commandes:"
    echo ""
    echo "   git remote add origin https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"
    echo "   git push -u origin main"
    echo "   git push -u origin dev"
    echo ""
    
    read -p "Appuyez sur ENTER une fois le repo créé sur GitHub..." WAIT
    
    echo ""
    echo "🔗 Ajout du remote origin..."
    git remote add origin "https://github.com/$GITHUB_USERNAME/$REPO_NAME.git" 2>/dev/null || \
        git remote set-url origin "https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"
    
    echo ""
    echo "📤 Push vers GitHub..."
    echo "   (vous devrez peut-être entrer vos credentials)"
    
    git push -u origin main || {
        echo ""
        echo "⚠️  Si vous avez une erreur d'authentification:"
        echo "💡 Utilisez un Personal Access Token au lieu du mot de passe"
        echo "   Créez-en un sur: https://github.com/settings/tokens"
        echo "   Scopes nécessaires: repo, workflow"
        exit 1
    }
    
    git push -u origin dev || echo "⚠️  Erreur lors du push de la branche dev"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎉 Repository GitHub créé avec succès !"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 État actuel:"
git remote -v
echo ""
git branch -a
echo ""
echo "🔗 Repository URL:"
echo "   https://github.com/$GITHUB_USERNAME/$REPO_NAME"
echo ""
echo "📝 Next steps:"
echo "   1. Vérifier le repository sur GitHub"
echo "   2. Ajouter les secrets pour GitHub Actions (Settings → Secrets)"
echo "   3. Inviter des collaborateurs si nécessaire"
echo "   4. Configurer les branch protection rules sur main"
echo ""
echo "🚀 Pour développer:"
echo "   git checkout dev      # Basculer sur la branche dev"
echo "   git checkout main     # Retour sur main"
echo ""
echo "💡 Workflow recommandé:"
echo "   - Développer sur 'dev'"
echo "   - Merger sur 'main' pour déployer en production"
echo ""
echo "✅ Setup terminé !"
