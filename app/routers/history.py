from fastapi import APIRouter, Query
from typing import Optional
from app.database.crud import get_history

router = APIRouter()


@router.get("/transactions/history")
def transaction_history(
    page: int = Query(1, ge=1, description="Numéro de page"),
    page_size: int = Query(20, ge=1, le=100, description="Résultats par page"),
    date: Optional[str] = Query(None, description="Filtrer par date, format YYYY-MM-DD"),
    label: Optional[int] = Query(None, ge=0, le=1, description="Filtrer par label (0=légitime, 1=fraude)"),
):
    results = get_history(page=page, page_size=page_size, date_filter=date, label_filter=label)
    return {
        "page": page,
        "page_size": page_size,
        "count": len(results),
        "results": results,
    }