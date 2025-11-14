# 🎙️ Voice Agent SaaS

**Backend Python complet** pour agent vocal IA autonome en temps réel. Conçu pour le **Hackathon Station F** avec Mistral, ElevenLabs et Google Cloud.

## 🎯 Concept

Un SaaS qui permet aux entreprises (restaurants, coiffeurs, médecins) d'avoir un **numéro de téléphone intelligent**. Lorsqu'un client appelle, un **agent IA vocal** répond en temps réel :
- 🎤 **Voix → Texte** (STT via Twilio/Deepgram)
- 🤖 **Texte → IA** (LLM Mistral)
- 🔊 **IA → Voix** (TTS ElevenLabs)
- ☎️ **Voix → Client** (retour Twilio)

Chaque appel crée une **session indépendante** avec contexte spécifique à l'entreprise (horaires, menu, services).

---

## 🏗️ Architecture

```
┌─────────────┐
│   Client    │
│  (appelle)  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│     Twilio      │  ◄── Numéro de téléphone
│  Webhook + WS   │
└────────┬────────┘
         │
         ▼
┌──────────────────────────────┐
│     FastAPI Backend          │
│  /twilio/webhook (TwiML)     │
│  /twilio/stream (WebSocket)  │
│  /admin/business (CRUD)      │
└────────┬─────────────────────┘
         │
         ▼
┌──────────────────────────────┐
│    Pipecat Pipeline          │
│  ┌────────────────────────┐  │
│  │ 1. Audio Stream (WS)   │  │
│  │ 2. STT Transcription   │  │
│  │ 3. Mistral LLM         │◄─┼── Context entreprise
│  │ 4. ElevenLabs TTS      │  │
│  │ 5. Audio → Twilio      │  │
│  └────────────────────────┘  │
└──────────────────────────────┘
         │
         ▼
┌──────────────────┐
│  Supabase (PG)   │  ◄── business_profiles
│  PostgreSQL      │       (nom, voix, horaires)
└──────────────────┘
```

---

## 🧱 Stack Technique

| Couche | Technologie |
|--------|-------------|
| **Backend** | Python 3.10+, FastAPI |
| **Base de données** | PostgreSQL (Supabase) |
| **Pipeline vocal** | Pipecat (orchestration) |
| **LLM** | Mistral AI (mistral-large) |
| **TTS** | ElevenLabs API |
| **Téléphonie** | Twilio Programmable Voice + WebSocket |
| **Déploiement** | Google Cloud Run (Docker) |
| **CI/CD** | GitHub Actions |
| **Dev local** | ngrok + uvicorn |

---

## 📦 Installation

### Prérequis

- Python 3.10+
- PostgreSQL (ou compte Supabase)
- Compte Twilio avec numéro de téléphone
- Clé API Mistral
- Clé API ElevenLabs
- Google Cloud CLI (pour déploiement)
- ngrok (dev local)

### 1. Cloner le repo

```bash
git clone https://github.com/votre-compte/voice-agent-saas.git
cd voice-agent-saas
```

### 2. Créer un environnement virtuel

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configuration

Copier `.env.template` vers `.env` et remplir les variables :

```bash
cp .env.template .env
```

**Variables requises dans `.env` :**

```env
# Database
DATABASE_URL=postgresql://user:password@host:5432/dbname
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=your_supabase_key

# Twilio
TWILIO_ACCOUNT_SID=ACxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+33123456789

# Mistral AI
MISTRAL_API_KEY=your_mistral_api_key

# ElevenLabs
ELEVENLABS_API_KEY=your_elevenlabs_api_key
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM  # Rachel voice

# API Security
ADMIN_API_KEY=your_secret_admin_key

# Google Cloud (optionnel pour dev local)
GCP_PROJECT_ID=your-project-id
GCP_REGION=europe-west1
```

### 5. Initialiser la base de données

```bash
# Créer les tables
python -m scripts.init_db
```

---

## 🚀 Développement Local

### Lancer le serveur

```bash
# Méthode 1 : Script automatisé (avec ngrok)
chmod +x scripts/start.sh
./scripts/start.sh

# Méthode 2 : Manuel
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Le serveur démarre sur `http://localhost:8000`

### Exposer avec ngrok (pour Twilio)

```bash
ngrok http 8000
```

Copier l'URL ngrok (ex: `https://abc123.ngrok.io`) et configurer Twilio :
1. Aller sur [Twilio Console](https://console.twilio.com)
2. Sélectionner votre numéro de téléphone
3. Dans "Voice Configuration" → "A CALL COMES IN"
4. Mettre : `https://abc123.ngrok.io/twilio/webhook`

---

## 📡 API Endpoints

### Health Check

```http
GET /
```

**Réponse :**
```json
{
  "status": "healthy",
  "service": "voice-agent-saas",
  "version": "1.0.0"
}
```

---

### Webhook Twilio (Entrée d'appel)

```http
POST /twilio/webhook
Content-Type: application/x-www-form-urlencoded
```

**Paramètres (envoyés par Twilio) :**
- `From` : numéro appelant
- `To` : numéro appelé (votre numéro Twilio)
- `CallSid` : ID unique de l'appel

**Réponse (TwiML) :**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say language="fr-FR">Bonjour, je vous mets en relation avec notre assistant.</Say>
  <Connect>
    <Stream url="wss://votre-domaine.com/twilio/stream" />
  </Connect>
</Response>
```

---

### WebSocket Stream (Pipeline vocal)

```
WS /twilio/stream
```

**Protocole Twilio Media Streams :**
1. `connected` : connexion établie
2. `start` : début du stream audio
3. `media` : paquets audio (base64, μ-law, 8kHz)
4. `stop` : fin du stream

**Pipeline Pipecat :**
- Décode audio → STT → Mistral → ElevenLabs → Encode audio → Twilio

---

### Admin - Créer un profil entreprise

```http
POST /admin/business
Authorization: Bearer YOUR_ADMIN_API_KEY
Content-Type: application/json
```

**Body :**
```json
{
  "business_name": "Le Petit Bistrot",
  "phone_number": "+33123456789",
  "context": {
    "type": "restaurant",
    "hours": "Ouvert du lundi au samedi, 12h-14h et 19h-22h",
    "services": "Restaurant traditionnel français, spécialités de saison",
    "booking": true
  },
  "voice_id": "21m00Tcm4TlvDq8ikWAM",
  "system_prompt": "Tu es l'assistant vocal du Petit Bistrot. Tu es chaleureux, professionnel et tu aides les clients à réserver une table."
}
```

**Réponse :**
```json
{
  "id": "uuid",
  "business_name": "Le Petit Bistrot",
  "phone_number": "+33123456789",
  "created_at": "2025-11-15T10:30:00Z"
}
```

---

### Admin - Récupérer tous les profils

```http
GET /admin/business
Authorization: Bearer YOUR_ADMIN_API_KEY
```

**Réponse :**
```json
{
  "businesses": [
    {
      "id": "uuid",
      "business_name": "Le Petit Bistrot",
      "phone_number": "+33123456789",
      "active": true
    }
  ]
}
```

---

### Admin - Mettre à jour un profil

```http
PUT /admin/business/{business_id}
Authorization: Bearer YOUR_ADMIN_API_KEY
Content-Type: application/json
```

**Body :**
```json
{
  "active": false,
  "context": {
    "hours": "Fermé temporairement pour travaux"
  }
}
```

---

## 🧪 Tests

### Lancer tous les tests

```bash
pytest
```

### Tests avec couverture

```bash
pytest --cov=app --cov-report=html
```

### Tests spécifiques

```bash
# Tests routes
pytest tests/test_routes.py

# Tests services
pytest tests/test_services.py
```

---

## 🐳 Docker

### Build de l'image

```bash
docker build -t voice-agent-saas .
```

### Run en local

```bash
docker run -p 8000:8000 --env-file .env voice-agent-saas
```

### Docker Compose (dev)

```bash
docker-compose -f docker-compose.dev.yml up
```

---

## ☁️ Déploiement Google Cloud Run

### 1. Configurer gcloud

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
```

### 2. Build et push l'image

```bash
# Build avec Cloud Build
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/voice-agent-saas

# Ou avec Docker
docker build -t gcr.io/YOUR_PROJECT_ID/voice-agent-saas .
docker push gcr.io/YOUR_PROJECT_ID/voice-agent-saas
```

### 3. Déployer sur Cloud Run

```bash
gcloud run deploy voice-agent-saas \
  --image gcr.io/YOUR_PROJECT_ID/voice-agent-saas \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated \
  --set-env-vars DATABASE_URL=$DATABASE_URL,MISTRAL_API_KEY=$MISTRAL_API_KEY
```

### 4. Configurer Twilio avec l'URL Cloud Run

```
https://voice-agent-saas-xxx-ew.a.run.app/twilio/webhook
```

---

## 🔐 Sécurité

- **Variables sensibles** : jamais commitées (`.gitignore` inclus)
- **API Admin** : authentification par clé API (Bearer token)
- **Twilio** : validation de signature (optionnel, à implémenter)
- **Rate limiting** : à ajouter en production
- **HTTPS** : obligatoire en production (Cloud Run le fournit)

---

## 📊 Monitoring

### Logs structurés

Tous les logs sont en **JSON** pour faciliter l'analyse :

```json
{
  "timestamp": "2025-11-15T10:30:00Z",
  "level": "INFO",
  "service": "voice-agent-saas",
  "call_sid": "CAxxxx",
  "business_id": "uuid",
  "message": "Call started"
}
```

### Google Cloud Logging

Les logs sont automatiquement envoyés à Cloud Logging en production.

---

## 🛠️ Architecture du Code

```
voice-agent-saas/
├── app/
│   ├── core/
│   │   ├── config.py          # Configuration (Pydantic Settings)
│   │   ├── database.py        # Connexion Supabase/PostgreSQL
│   │   └── logging.py         # Logging structuré JSON
│   ├── models/
│   │   ├── __init__.py
│   │   └── business.py        # SQLAlchemy models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── pipecat_service.py # Pipeline vocal Pipecat
│   │   ├── mistral_service.py # Client Mistral AI
│   │   └── elevenlabs_service.py # Client ElevenLabs TTS
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health.py          # Health check
│   │   ├── twilio.py          # Webhook et WebSocket
│   │   └── admin.py           # CRUD business profiles
│   └── main.py                # Point d'entrée FastAPI
├── tests/
│   ├── test_routes.py         # Tests unitaires routes
│   └── test_services.py       # Tests unitaires services
├── scripts/
│   ├── start.sh               # Lancement dev + ngrok
│   └── init_db.py             # Initialisation BDD
├── .github/
│   └── workflows/
│       └── ci.yml             # CI/CD (lint, test, build)
├── Dockerfile                 # Production (Cloud Run)
├── docker-compose.dev.yml     # Dev local
├── requirements.txt           # Dépendances Python
├── .env.template              # Template variables d'environnement
├── .gitignore
└── README.md
```

---

## 🎓 Hackathon Station F - Checklist

### ✅ Critères techniques
- [x] **Mistral AI** : LLM pour génération de réponses
- [x] **ElevenLabs** : Synthèse vocale haute qualité
- [x] **Google Cloud** : Déploiement Cloud Run
- [x] MVP fonctionnel et démontrable
- [x] Code maintenable par un seul fondateur
- [x] Architecture scalable

### 🎯 Cas d'usage démo
1. Appeler le numéro Twilio
2. L'agent IA répond : "Bonjour, je suis l'assistant du Petit Bistrot. Comment puis-je vous aider ?"
3. Client : "Quels sont vos horaires ?"
4. Agent IA : "Nous sommes ouverts du lundi au samedi, de 12h à 14h et de 19h à 22h."
5. Client : "Je voudrais réserver pour ce soir, 2 personnes"
6. Agent IA : "Parfait, je note votre réservation pour 2 personnes ce soir. À quelle heure souhaitez-vous venir ?"

---

## 🚧 Roadmap (Post-MVP)

- [ ] Multi-langue (anglais, espagnol)
- [ ] Intégration calendrier (Google Calendar, Calendly)
- [ ] Analytics des appels (durée, satisfaction)
- [ ] Dashboard admin (Next.js)
- [ ] Paiement par carte (prise de réservation avec acompte)
- [ ] Webhooks sortants (CRM, Zapier)
- [ ] RAG avec Qdrant (contexte documentaire entreprise)

---

## 📝 Licence

MIT License - Hackathon Station F 2025

---

## 🙋 Support

Pour toute question :
- **Email** : support@voice-agent-saas.com
- **GitHub Issues** : [Ouvrir un ticket](https://github.com/votre-compte/voice-agent-saas/issues)

---

**Built with ❤️ for Station F Hackathon**
