import joblib
from pathlib import Path
import pandas as pd

ARTIFACTS_DIR = Path(__file__).parent / "artifacts"

FEATURES_ORDER = [
    'amt', 'heure_transaction', 'jour_semaine', 'mois', 'is_nuit', 'is_weekend',
    'age_porteur', 'distance_client_tpe', 'delta_temps_meme_carte', 'freq_terminal_24h',
    'montant_vs_moy_terminal', 'mcc_risque', 'montant_z_score_global',
    'montant_x_distance', 'nuit_x_montant', 'age_risque'
]


class Predictor:
    def __init__(self):
        self.model = joblib.load(ARTIFACTS_DIR / "best_model_final.pkl")
        self.imputer = joblib.load(ARTIFACTS_DIR / "imputer.pkl")
        self.scaler = joblib.load(ARTIFACTS_DIR / "scaler.pkl")
        self.threshold = joblib.load(ARTIFACTS_DIR / "best_threshold_final.pkl")

        self.references = {
            "terminal_stats_train": joblib.load(ARTIFACTS_DIR / "terminal_stats_train.pkl"),
            "global_amt_stats": joblib.load(ARTIFACTS_DIR / "global_amt_stats.pkl"),
            "mcc_risk_train": joblib.load(ARTIFACTS_DIR / "mcc_risk_train.pkl"),
            "default_mcc_risque": joblib.load(ARTIFACTS_DIR / "default_mcc_risque.pkl"),
            "age_risk_map": joblib.load(ARTIFACTS_DIR / "age_risk_map.pkl"),
            "default_age_risque": joblib.load(ARTIFACTS_DIR / "default_age_risque.pkl"),
            "median_delta_temps": joblib.load(ARTIFACTS_DIR / "median_delta_temps.pkl"),
        }
        print("Predictor initialisé : modèle, transformateurs et tables de référence chargés.")

    def predict(self, features_dict: dict) -> tuple[float, int]:
        X = pd.DataFrame([features_dict])[FEATURES_ORDER]
        X_imputed = self.imputer.transform(X)
        X_scaled = self.scaler.transform(X_imputed)
        proba = self.model.predict_proba(X_scaled)[0, 1]
        label = int(proba >= self.threshold)
        return float(proba), label


# Instance unique chargée une fois au démarrage de l'API (évite de recharger le modèle à chaque requête)
predictor = Predictor()