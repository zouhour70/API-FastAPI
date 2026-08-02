from fastapi import APIRouter, HTTPException
from datetime import datetime
from app.models.schemas import TransactionInput, PredictionOutput
from app.ml.feature_engineering import build_features
from app.ml.predictor import predictor
from app.database.crud import insert_prediction

router = APIRouter()


@router.post("/predict", response_model=PredictionOutput)
def predict_transaction(transaction: TransactionInput):
    try:
        tx_dict = transaction.model_dump()
        features, cc_hash, terminal_id = build_features(tx_dict, predictor.references)
        score, label = predictor.predict(features)

        insert_prediction({
            "cc_num_hash": cc_hash,
            "terminal_id": terminal_id,
            "timestamp": tx_dict["trans_date_trans_time"],
            "amt": tx_dict["amt"],
            "category": tx_dict["category"],
            "lat": tx_dict["lat"],
            "long": tx_dict["long"],
            "merch_lat": tx_dict["merch_lat"],
            "merch_long": tx_dict["merch_long"],
            "score_risque": score,
            "label": label,
            "seuil_utilise": predictor.threshold,
        })

        return PredictionOutput(
            score_risque=round(score, 4),
            label=label,
            seuil_utilise=predictor.threshold,
            horodatage=datetime.now().isoformat(),
            terminal_id=terminal_id,
        )
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Erreur de traitement : {str(e)}")