from fastapi import APIRouter, Depends
from app.auth.security import verify_token
from app.ml.predictor import predictor, Predictor

router = APIRouter()


@router.post("/retrain")
def retrain_model(authorized: bool = Depends(verify_token)):
    """
    Recharge le modèle depuis les fichiers .pkl présents dans artifacts/.
    Le réentraînement complet du pipeline (notebook) doit être fait séparément en amont ;
    cet endpoint permet de basculer sur un nouveau modèle sans redémarrer l'API (BNF-09).
    """
    global predictor
    new_predictor = Predictor()
    predictor.model = new_predictor.model
    predictor.imputer = new_predictor.imputer
    predictor.scaler = new_predictor.scaler
    predictor.threshold = new_predictor.threshold
    predictor.references = new_predictor.references

    return {"status": "modèle rechargé avec succès", "threshold": predictor.threshold}