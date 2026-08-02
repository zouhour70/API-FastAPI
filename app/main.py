from fastapi import FastAPI
from app.database.db import init_db
from app.routers import predict, health, history, retrain

app = FastAPI(
    title="API de Détection de Fraude TPE",
    description="Système de détection de fraude sur transactions par terminal de paiement électronique.",
    version="1.0.0",
)

# Initialisation de la base SQLite au démarrage
init_db()

# Enregistrement des routes
app.include_router(health.router, tags=["Monitoring"])
app.include_router(predict.router, tags=["Prédiction"])
app.include_router(history.router, tags=["Historique"])
app.include_router(retrain.router, tags=["Administration"])


@app.get("/")
def root():
    return {"message": "API de Détection de Fraude TPE — voir /docs pour la documentation Swagger"}