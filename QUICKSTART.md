# Voice Agent SaaS - Aide Rapide ⚡

## 🚀 Démarrage Rapide

```bash
# 1. Cloner et configurer
git clone https://github.com/votre-compte/voice-agent-saas.git
cd voice-agent-saas
cp .env.template .env
# Éditer .env avec vos clés API

# 2. Installer et lancer
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
./scripts/start.sh
```

## 📚 Commandes Utiles

### Développement Local

```bash
# Démarrer le serveur
uvicorn app.main:app --reload

# Lancer avec script (+ ngrok)
./scripts/start.sh

# Tests
pytest
pytest --cov=app

# Linting
ruff check app/
black --check app/

# Docker local
docker-compose -f docker-compose.dev.yml up
```

### Base de Données

```bash
# Initialiser les tables
python scripts/init_db.py

# Ajouter des données d'exemple
python scripts/seed_db.py

# Connexion directe
psql $DATABASE_URL
```

### API Admin

```bash
# Créer un business
curl -X POST http://localhost:8000/admin/business \
  -H "Authorization: Bearer $ADMIN_API_KEY" \
  -H "Content-Type: application/json" \
  -d @business.json

# Lister les business
curl http://localhost:8000/admin/business \
  -H "Authorization: Bearer $ADMIN_API_KEY"
```

### Déploiement

```bash
# Build Docker
docker build -t voice-agent-saas .

# Déployer sur Cloud Run
./scripts/deploy.sh production

# Via gcloud
gcloud builds submit --tag gcr.io/PROJECT_ID/voice-agent-saas
gcloud run deploy voice-agent-saas \
  --image gcr.io/PROJECT_ID/voice-agent-saas \
  --region europe-west1
```

## 🔍 Debugging

```bash
# Vérifier la config
python -c "from app.core.config import settings; print(settings)"

# Tester la DB
python -c "from app.core.database import check_db_connection; print(check_db_connection())"

# Tester Mistral
python -c "from app.services.mistral_service import mistral_service; import asyncio; print(asyncio.run(mistral_service.generate_response('Test', 'System')))"

# Logs en temps réel
tail -f app.log

# Logs Cloud Run
gcloud run services logs tail voice-agent-saas --region europe-west1
```

## 📞 Contacts Rapides

- **Documentation complète**: README.md
- **Tests**: TESTING.md
- **Déploiement**: DEPLOYMENT.md
- **Issues GitHub**: github.com/votre-compte/voice-agent-saas/issues

## 🎯 Endpoints Principaux

- `GET /` - Health check
- `GET /health` - Health détaillé
- `POST /twilio/webhook` - Webhook appel Twilio
- `WS /twilio/stream` - WebSocket audio
- `POST /admin/business` - Créer business (admin)
- `GET /admin/business` - Lister business (admin)

## 🔑 Variables d'Environnement Essentielles

```env
DATABASE_URL=postgresql://...
TWILIO_ACCOUNT_SID=ACxxx
TWILIO_AUTH_TOKEN=xxx
MISTRAL_API_KEY=xxx
ELEVENLABS_API_KEY=xxx
ADMIN_API_KEY=xxx
```

## 🎓 Stack Tech

- **Backend**: Python 3.11 + FastAPI
- **Database**: PostgreSQL (Supabase)
- **AI**: Mistral (LLM) + ElevenLabs (TTS)
- **Téléphonie**: Twilio
- **Déploiement**: Google Cloud Run (Docker)
- **CI/CD**: GitHub Actions

---

**Pour plus de détails, consultez README.md** 📖
