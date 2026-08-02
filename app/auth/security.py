from fastapi import Header, HTTPException
from app.config import API_TOKEN


def verify_token(x_api_key: str = Header(...)):
    """Protège /retrain (BNF-03). Le client doit envoyer le header X-API-Key."""
    if x_api_key != API_TOKEN:
        raise HTTPException(status_code=401, detail="Token API invalide ou manquant.")
    return True