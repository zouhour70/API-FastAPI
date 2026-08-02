# API de Détection de Fraude TPE

## Installation
\`\`\`bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
\`\`\`

## Lancement
\`\`\`bash
uvicorn app.main:app --reload
\`\`\`
API disponible sur http://127.0.0.1:8000/docs

## Endpoints
- POST /predict — score de risque d'une transaction
- GET /health — état du service et version du modèle
- GET /transactions/history — historique paginé
- POST /retrain — rechargement du modèle (protégé par token)