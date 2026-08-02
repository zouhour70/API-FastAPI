import json
from pathlib import Path
from fastapi import APIRouter

router = APIRouter()

METADATA_PATH = Path(__file__).parent.parent / "ml" / "artifacts" / "metadata_final.json"


@router.get("/health")
def health_check():
    with open(METADATA_PATH) as f:
        metadata = json.load(f)

    return {
        "status": "ok",
        "model_type": metadata["model_type"],
        "model_trained_on": metadata["date"],
        "threshold": metadata["threshold"],
        "criteria_met": metadata["criteria_met"],
    }