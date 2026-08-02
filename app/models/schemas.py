from pydantic import BaseModel, Field, field_validator
from datetime import datetime


class TransactionInput(BaseModel):
    """Champs bruts envoyés par l'app Flutter — mêmes noms/format que le dataset Sparkov."""
    cc_num: str = Field(..., description="Numéro de carte (sera haché, jamais stocké en clair)")
    merchant: str = Field(..., description="Identifiant du marchand")
    city: str = Field(..., description="Ville du terminal")
    category: str = Field(..., description="Catégorie MCC du commerce")
    amt: float = Field(..., gt=0, description="Montant de la transaction")
    lat: float = Field(..., ge=-90, le=90, description="Latitude du porteur")
    long: float = Field(..., ge=-180, le=180, description="Longitude du porteur")
    merch_lat: float = Field(..., ge=-90, le=90, description="Latitude du terminal")
    merch_long: float = Field(..., ge=-180, le=180, description="Longitude du terminal")
    dob: str = Field(..., description="Date de naissance du porteur, format ISO (YYYY-MM-DD)")
    trans_date_trans_time: str = Field(..., description="Horodatage transaction, format ISO")

    @field_validator("dob", "trans_date_trans_time")
    @classmethod
    def validate_date_format(cls, v):
        try:
            datetime.fromisoformat(v)
        except ValueError:
            raise ValueError("Format de date invalide, attendu ISO (ex: 2026-08-02T14:30:00)")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "cc_num": "4532015112830366",
                "merchant": "fraud_Rippin, Kub and Mann",
                "city": "Sfax",
                "category": "grocery_pos",
                "amt": 45.30,
                "lat": 34.7406,
                "long": 10.7603,
                "merch_lat": 34.7500,
                "merch_long": 10.7700,
                "dob": "1990-05-14",
                "trans_date_trans_time": "2026-08-02T14:30:00"
            }
        }


class PredictionOutput(BaseModel):
    score_risque: float
    label: int
    seuil_utilise: float
    horodatage: str
    terminal_id: str