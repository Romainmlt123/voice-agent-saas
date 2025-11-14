# 🧪 Guide de Test et Démonstration

Ce guide vous aide à tester rapidement le Voice Agent SaaS.

## 🎯 Scénarios de Test

### 1. Test Santé de l'API

```bash
# Health check simple
curl http://localhost:8000/

# Health check détaillé
curl http://localhost:8000/health
```

**Réponse attendue :**
```json
{
  "status": "healthy",
  "service": "voice-agent-saas",
  "version": "1.0.0"
}
```

---

### 2. Créer un Profil Business (Admin)

```bash
curl -X POST http://localhost:8000/admin/business \
  -H "Authorization: Bearer YOUR_ADMIN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "business_name": "Restaurant La Belle Époque",
    "phone_number": "+33612345678",
    "voice_id": "21m00Tcm4TlvDq8ikWAM",
    "system_prompt": "Tu es l assistant vocal du restaurant La Belle Époque. Tu es chaleureux et professionnel.",
    "context": {
      "type": "restaurant",
      "hours": "12h-14h et 19h-22h du mardi au samedi",
      "services": "Cuisine française gastronomique",
      "booking": true
    }
  }'
```

---

### 3. Lister les Profils Business

```bash
curl http://localhost:8000/admin/business \
  -H "Authorization: Bearer YOUR_ADMIN_API_KEY"
```

---

### 4. Test du Pipeline Vocal (Mock)

```bash
# Simuler une entrée vocale
curl -X POST http://localhost:8000/twilio/voice-input \
  -H "Content-Type: application/json" \
  -d '{
    "call_sid": "CA1234567890",
    "text": "Quels sont vos horaires ?"
  }'
```

**Réponse attendue :**
- Audio en base64 (MP3)
- Réponse générée par Mistral + ElevenLabs

---

### 5. Test du Webhook Twilio

```bash
# Simuler un appel entrant de Twilio
curl -X POST http://localhost:8000/twilio/webhook \
  -d "CallSid=CA1234567890" \
  -d "From=+33612345678" \
  -d "To=+33123456789"
```

**Réponse attendue (TwiML) :**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say language="fr-FR">Veuillez patienter...</Say>
  <Connect>
    <Stream url="wss://votre-domaine.com/twilio/stream"/>
  </Connect>
</Response>
```

---

## 🎭 Test en Conditions Réelles (Twilio)

### Prérequis
1. Compte Twilio avec un numéro de téléphone
2. Serveur exposé publiquement (ngrok ou Cloud Run)

### Configuration Twilio

1. Aller sur [Twilio Console](https://console.twilio.com)
2. Sélectionner votre numéro
3. Dans "Voice Configuration":
   - **A CALL COMES IN**: Webhook
   - **URL**: `https://votre-domaine.com/twilio/webhook`
   - **HTTP**: POST

### Test d'Appel

1. Appeler votre numéro Twilio avec votre téléphone
2. L'agent IA devrait répondre avec un message de bienvenue
3. Parler naturellement et tester la conversation

**Exemple de conversation :**
```
👤 Client: "Bonjour, quels sont vos horaires ?"
🤖 Agent:  "Bonjour ! Nous sommes ouverts du mardi au samedi, 
           de 12h à 14h et de 19h à 22h. Puis-je vous aider 
           avec autre chose ?"

👤 Client: "Je voudrais réserver pour ce soir"
🤖 Agent:  "Parfait ! Pour combien de personnes souhaitez-vous 
           réserver ce soir ?"
```

---

## 🧪 Tests Automatisés

```bash
# Lancer tous les tests
pytest

# Tests avec verbosité
pytest -v

# Tests avec couverture
pytest --cov=app --cov-report=html

# Tests spécifiques
pytest tests/test_routes.py::TestAdminRoutes::test_create_business_profile_success
```

---

## 📊 Monitoring en Développement

### Logs en temps réel

```bash
# Dans un terminal séparé
tail -f app.log

# Ou avec Docker
docker-compose -f docker-compose.dev.yml logs -f app
```

### Ngrok Inspector

Ouvrir http://localhost:4040 pour voir :
- Toutes les requêtes HTTP/WebSocket
- Headers
- Body
- Réponses

---

## 🐛 Debugging

### Problème : L'API ne démarre pas

**Vérifications :**
1. `.env` file existe et est configuré
2. Database est accessible
3. Toutes les dépendances sont installées

```bash
# Tester la connexion DB
python -c "from app.core.database import check_db_connection; print(check_db_connection())"

# Tester l'import de l'app
python -c "from app.main import app; print('OK')"
```

### Problème : Twilio ne peut pas joindre le webhook

**Solutions :**
1. Vérifier que ngrok est lancé
2. Vérifier l'URL configurée dans Twilio
3. Vérifier les logs ngrok: http://localhost:4040

### Problème : Mistral/ElevenLabs retourne des erreurs

**Vérifications :**
1. Clés API valides dans `.env`
2. Quota API non dépassé
3. Format des requêtes correct

```bash
# Test Mistral
python -c "from app.services.mistral_service import mistral_service; import asyncio; print(asyncio.run(mistral_service.generate_response('Test', 'System')))"

# Test ElevenLabs
python -c "from app.services.elevenlabs_service import elevenlabs_service; import asyncio; print(len(asyncio.run(elevenlabs_service.text_to_speech('Test'))))"
```

---

## 🎬 Démonstration Hackathon

### Script de démo (5 minutes)

1. **Introduction (30s)**
   - Montrer l'architecture sur le README
   - Expliquer le problème résolu

2. **Création d'un business (1min)**
   - POST `/admin/business` avec Postman/curl
   - Montrer la réponse JSON

3. **Configuration Twilio (30s)**
   - Montrer l'interface Twilio
   - URL du webhook configurée

4. **Appel en direct (2min)**
   - Appeler le numéro Twilio
   - Conversation naturelle avec l'agent
   - Démontrer la compréhension du contexte

5. **Monitoring (1min)**
   - Montrer les logs JSON structurés
   - Montrer ngrok inspector
   - Montrer la base de données (call_sessions)

---

## 📈 Métriques de Performance

### Latence attendue

- **Webhook TwiML**: < 200ms
- **Transcription audio**: ~500ms
- **Réponse Mistral**: ~1-2s
- **Synthèse ElevenLabs**: ~500ms
- **Total (bout-en-bout)**: ~2-3s

### Test de charge

```bash
# Installer hey
go install github.com/rakyll/hey@latest

# Test de charge sur health endpoint
hey -n 1000 -c 10 http://localhost:8000/health

# Test webhook
hey -n 100 -c 5 -m POST \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "CallSid=TEST&From=+33612345678&To=+33123456789" \
  http://localhost:8000/twilio/webhook
```

---

## 🎓 Ressources

- [Twilio Media Streams](https://www.twilio.com/docs/voice/twiml/stream)
- [Mistral AI API](https://docs.mistral.ai/)
- [ElevenLabs API](https://docs.elevenlabs.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pipecat Framework](https://github.com/pipecat-ai/pipecat)
