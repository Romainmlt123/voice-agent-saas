# 🚀 Guide de Déploiement - Voice Agent SaaS

Guide complet pour déployer le Voice Agent SaaS sur Google Cloud Run.

---

## 📋 Prérequis

- [ ] Compte Google Cloud avec facturation activée
- [ ] Google Cloud SDK installé (`gcloud`)
- [ ] Compte Twilio avec numéro de téléphone
- [ ] Clés API: Mistral, ElevenLabs
- [ ] Base de données PostgreSQL (Supabase recommandé)

---

## 🎯 Étape 1 : Configuration Google Cloud

### 1.1 Créer un projet

```bash
# Créer un nouveau projet
gcloud projects create voice-agent-saas --name="Voice Agent SaaS"

# Définir le projet actif
gcloud config set project voice-agent-saas

# Activer la facturation (via console web)
```

### 1.2 Activer les APIs nécessaires

```bash
# Activer Cloud Run
gcloud services enable run.googleapis.com

# Activer Container Registry
gcloud services enable containerregistry.googleapis.com

# Activer Cloud Build
gcloud services enable cloudbuild.googleapis.com

# Activer Secret Manager (pour les variables sensibles)
gcloud services enable secretmanager.googleapis.com
```

---

## 🗄️ Étape 2 : Configuration Base de Données

### Option A : Supabase (Recommandé)

1. Créer un compte sur [supabase.com](https://supabase.com)
2. Créer un nouveau projet
3. Récupérer l'URL PostgreSQL :
   - **Settings** → **Database** → **Connection string**
   - Format: `postgresql://postgres:[PASSWORD]@db.[PROJECT].supabase.co:5432/postgres`

### Option B : Cloud SQL (Google Cloud)

```bash
# Créer une instance Cloud SQL
gcloud sql instances create voice-agent-db \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=europe-west1

# Créer une base de données
gcloud sql databases create voice_agent_db \
  --instance=voice-agent-db

# Créer un utilisateur
gcloud sql users create voiceagent \
  --instance=voice-agent-db \
  --password=YOUR_SECURE_PASSWORD
```

---

## 🔐 Étape 3 : Configuration des Secrets

### Méthode 1 : Secret Manager (Production)

```bash
# Stocker les secrets
echo -n "postgresql://..." | gcloud secrets create database-url --data-file=-
echo -n "your_mistral_key" | gcloud secrets create mistral-api-key --data-file=-
echo -n "your_elevenlabs_key" | gcloud secrets create elevenlabs-api-key --data-file=-
echo -n "your_twilio_sid" | gcloud secrets create twilio-account-sid --data-file=-
echo -n "your_twilio_token" | gcloud secrets create twilio-auth-token --data-file=-
echo -n "your_admin_key" | gcloud secrets create admin-api-key --data-file=-

# Donner accès à Cloud Run
gcloud secrets add-iam-policy-binding database-url \
  --member="serviceAccount:PROJECT_NUMBER-compute@developer.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

### Méthode 2 : Variables d'environnement (Développement)

Les secrets seront passés directement lors du déploiement.

---

## 🏗️ Étape 4 : Build et Push de l'Image Docker

### 4.1 Build local puis push

```bash
# Build l'image
docker build -t gcr.io/voice-agent-saas/voice-agent-saas:latest .

# Authentification Docker
gcloud auth configure-docker

# Push vers Container Registry
docker push gcr.io/voice-agent-saas/voice-agent-saas:latest
```

### 4.2 Build avec Cloud Build (Recommandé)

```bash
# Build directement sur GCP
gcloud builds submit --tag gcr.io/voice-agent-saas/voice-agent-saas:latest
```

---

## ☁️ Étape 5 : Déploiement sur Cloud Run

### 5.1 Déploiement initial

```bash
gcloud run deploy voice-agent-saas \
  --image gcr.io/voice-agent-saas/voice-agent-saas:latest \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 2 \
  --timeout 300 \
  --max-instances 10 \
  --min-instances 1 \
  --set-env-vars "APP_ENV=production" \
  --set-env-vars "DATABASE_URL=postgresql://..." \
  --set-env-vars "MISTRAL_API_KEY=..." \
  --set-env-vars "ELEVENLABS_API_KEY=..." \
  --set-env-vars "TWILIO_ACCOUNT_SID=..." \
  --set-env-vars "TWILIO_AUTH_TOKEN=..." \
  --set-env-vars "TWILIO_PHONE_NUMBER=+33..." \
  --set-env-vars "ADMIN_API_KEY=..." \
  --set-env-vars "LOG_LEVEL=INFO"
```

### 5.2 Avec Secret Manager

```bash
gcloud run deploy voice-agent-saas \
  --image gcr.io/voice-agent-saas/voice-agent-saas:latest \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 2 \
  --set-secrets "DATABASE_URL=database-url:latest" \
  --set-secrets "MISTRAL_API_KEY=mistral-api-key:latest" \
  --set-secrets "ELEVENLABS_API_KEY=elevenlabs-api-key:latest" \
  --set-secrets "TWILIO_ACCOUNT_SID=twilio-account-sid:latest" \
  --set-secrets "TWILIO_AUTH_TOKEN=twilio-auth-token:latest" \
  --set-secrets "ADMIN_API_KEY=admin-api-key:latest" \
  --set-env-vars "APP_ENV=production,LOG_LEVEL=INFO"
```

### 5.3 Récupérer l'URL du service

```bash
# Obtenir l'URL publique
SERVICE_URL=$(gcloud run services describe voice-agent-saas \
  --region europe-west1 \
  --format 'value(status.url)')

echo "Service déployé sur: $SERVICE_URL"
```

---

## 📱 Étape 6 : Configuration Twilio

1. **Aller sur [Twilio Console](https://console.twilio.com/)**

2. **Sélectionner votre numéro de téléphone**

3. **Configurer le webhook :**
   - **Voice Configuration**
   - **A CALL COMES IN**: Webhook
   - **URL**: `https://voice-agent-saas-xxx.run.app/twilio/webhook`
   - **HTTP Method**: POST

4. **Tester l'appel :**
   - Appeler votre numéro Twilio
   - L'agent IA devrait répondre

---

## 🗄️ Étape 7 : Initialiser la Base de Données

### 7.1 Depuis Cloud Run

```bash
# Se connecter à une instance Cloud Run
gcloud run services proxy voice-agent-saas --region europe-west1 --port 8000
```

Dans un autre terminal :

```bash
# Initialiser les tables
curl http://localhost:8000/health
```

### 7.2 Manuellement via script

```bash
# Depuis votre machine locale avec DATABASE_URL configuré
python scripts/init_db.py

# Ajouter des exemples
python scripts/seed_db.py
```

---

## 🔧 Étape 8 : Configuration CI/CD

### 8.1 Configurer GitHub Secrets

Dans votre repo GitHub, aller dans **Settings** → **Secrets and variables** → **Actions**

Ajouter les secrets suivants :

```
GCP_PROJECT_ID=voice-agent-saas
GCP_REGION=europe-west1
GCP_SERVICE_ACCOUNT_KEY=<contenu du fichier JSON>
DATABASE_URL=postgresql://...
MISTRAL_API_KEY=xxx
ELEVENLABS_API_KEY=xxx
TWILIO_ACCOUNT_SID=xxx
TWILIO_AUTH_TOKEN=xxx
ADMIN_API_KEY=xxx
```

### 8.2 Créer un Service Account pour GitHub Actions

```bash
# Créer un service account
gcloud iam service-accounts create github-actions \
  --display-name="GitHub Actions"

# Donner les permissions nécessaires
gcloud projects add-iam-policy-binding voice-agent-saas \
  --member="serviceAccount:github-actions@voice-agent-saas.iam.gserviceaccount.com" \
  --role="roles/run.admin"

gcloud projects add-iam-policy-binding voice-agent-saas \
  --member="serviceAccount:github-actions@voice-agent-saas.iam.gserviceaccount.com" \
  --role="roles/storage.admin"

gcloud projects add-iam-policy-binding voice-agent-saas \
  --member="serviceAccount:github-actions@voice-agent-saas.iam.gserviceaccount.com" \
  --role="roles/iam.serviceAccountUser"

# Créer une clé JSON
gcloud iam service-accounts keys create key.json \
  --iam-account=github-actions@voice-agent-saas.iam.gserviceaccount.com

# Copier le contenu de key.json dans GitHub Secrets (GCP_SERVICE_ACCOUNT_KEY)
cat key.json
```

---

## 📊 Étape 9 : Monitoring et Logs

### 9.1 Voir les logs Cloud Run

```bash
# Logs en temps réel
gcloud run services logs tail voice-agent-saas \
  --region europe-west1

# Logs récents
gcloud run services logs read voice-agent-saas \
  --region europe-west1 \
  --limit 50
```

### 9.2 Dashboard Cloud Run

1. Aller sur [Cloud Console](https://console.cloud.google.com)
2. **Cloud Run** → **voice-agent-saas**
3. Onglet **Metrics** pour voir :
   - Nombre de requêtes
   - Latence
   - Erreurs
   - Utilisation mémoire/CPU

### 9.3 Alertes (Optionnel)

```bash
# Créer une alerte sur les erreurs
gcloud alpha monitoring policies create \
  --notification-channels=CHANNEL_ID \
  --display-name="Voice Agent Errors" \
  --condition-display-name="Error rate > 5%" \
  --condition-threshold-value=5 \
  --condition-threshold-duration=60s
```

---

## 🔄 Mise à Jour du Service

### Méthode 1 : Via GitHub (CI/CD)

```bash
# Commit et push sur la branche main
git add .
git commit -m "feat: nouvelle fonctionnalité"
git push origin main

# GitHub Actions déploie automatiquement
```

### Méthode 2 : Déploiement manuel

```bash
# Rebuild et redéployer
gcloud builds submit --tag gcr.io/voice-agent-saas/voice-agent-saas:v1.1.0

gcloud run deploy voice-agent-saas \
  --image gcr.io/voice-agent-saas/voice-agent-saas:v1.1.0 \
  --region europe-west1
```

---

## 🛡️ Sécurité

### Checklist de sécurité

- [ ] Variables sensibles dans Secret Manager
- [ ] HTTPS activé (automatique avec Cloud Run)
- [ ] CORS configuré correctement
- [ ] Rate limiting activé
- [ ] Validation Twilio signature
- [ ] Logs sans données sensibles
- [ ] IAM roles minimaux

### Activer la validation de signature Twilio

Dans `app/routes/twilio.py`, ajouter :

```python
from twilio.request_validator import RequestValidator

def validate_twilio_request(request: Request):
    validator = RequestValidator(settings.twilio_auth_token)
    signature = request.headers.get('X-Twilio-Signature', '')
    url = str(request.url)
    post_vars = dict(await request.form())
    
    if not validator.validate(url, post_vars, signature):
        raise HTTPException(status_code=403, detail="Invalid signature")
```

---

## 💰 Optimisation des Coûts

### Conseils

1. **Utiliser min-instances=0** en développement
2. **Optimiser la taille de l'image Docker** (multi-stage build déjà implémenté)
3. **Monitorer l'utilisation** des APIs tierces (Mistral, ElevenLabs)
4. **Mettre en cache** les réponses fréquentes
5. **Cloud Run tier gratuit** : 2 millions de requêtes/mois

### Estimation des coûts (1000 appels/mois)

- **Cloud Run** : ~5€/mois
- **Cloud SQL** (optionnel) : ~10€/mois
- **Mistral API** : ~20€/mois
- **ElevenLabs API** : ~30€/mois
- **Twilio** : ~10€/mois

**Total estimé : ~75€/mois**

---

## 🆘 Troubleshooting

### Problème : Service ne démarre pas

```bash
# Vérifier les logs
gcloud run services logs read voice-agent-saas --region europe-west1

# Vérifier les variables d'environnement
gcloud run services describe voice-agent-saas --region europe-west1
```

### Problème : Erreur 502/503

- Augmenter le timeout : `--timeout 600`
- Augmenter la mémoire : `--memory 2Gi`
- Vérifier la connexion DB

### Problème : Twilio ne peut pas joindre le webhook

- Vérifier que `--allow-unauthenticated` est activé
- Vérifier l'URL dans Twilio Console
- Tester manuellement : `curl https://YOUR_URL/twilio/webhook`

---

## ✅ Checklist Finale

Avant le hackathon :

- [ ] Service déployé et accessible
- [ ] Numéro Twilio configuré
- [ ] Base de données initialisée
- [ ] Au moins un business profile créé
- [ ] Test d'appel réussi
- [ ] Logs visibles dans Cloud Console
- [ ] Documentation à jour
- [ ] Demo script préparé

---

## 🎓 Ressources

- [Cloud Run Documentation](https://cloud.google.com/run/docs)
- [Twilio Voice Webhooks](https://www.twilio.com/docs/voice/twiml)
- [Google Cloud Free Tier](https://cloud.google.com/free)

---

**🚀 Bon déploiement et bon hackathon !**
