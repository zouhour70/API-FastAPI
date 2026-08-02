import hashlib
import numpy as np
from datetime import datetime
from app.database.crud import get_last_transaction_for_card, count_terminal_transactions_24h


def hash_cc_num(cc_num: str) -> str:
    """Respecte BNF-04 : jamais de PAN en clair. Hachage irréversible."""
    return hashlib.sha256(cc_num.encode()).hexdigest()


def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371
    lat1_rad, lon1_rad = np.radians(lat1), np.radians(lon1)
    lat2_rad, lon2_rad = np.radians(lat2), np.radians(lon2)
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2) ** 2
    c = 2 * np.arcsin(np.sqrt(a))
    return R * c


def build_features(transaction: dict, references: dict) -> dict:
    """
    Reconstruit exactement les 16 features du notebook à partir d'une transaction brute.
    'references' contient les objets chargés depuis reference_data/ (terminal_stats, mcc_risk, etc.)
    """
    ts = datetime.fromisoformat(transaction["trans_date_trans_time"])
    dob = datetime.fromisoformat(transaction["dob"])
    cc_hash = hash_cc_num(transaction["cc_num"])
    terminal_id = f"{transaction['merchant']}_{transaction['city']}"

    # Features temporelles
    heure_transaction = ts.hour
    jour_semaine = ts.weekday()
    mois = ts.month
    is_nuit = int(0 <= heure_transaction <= 5)
    is_weekend = int(jour_semaine in [5, 6])

    # Âge
    age_porteur = int((ts - dob).days / 365.25)

    # Distance
    distance_client_tpe = haversine_distance(
        transaction["lat"], transaction["long"],
        transaction["merch_lat"], transaction["merch_long"]
    )

    # Delta temps (option 1 : historique SQLite)
    last_tx = get_last_transaction_for_card(cc_hash)
    if last_tx:
        last_ts = datetime.fromisoformat(last_tx["timestamp"])
        delta_temps_meme_carte = (ts - last_ts).total_seconds()
    else:
        delta_temps_meme_carte = references["median_delta_temps"]

    # Fréquence terminal 24h (option 1 : historique SQLite)
    freq_terminal_24h = count_terminal_transactions_24h(terminal_id, ts) + 1  # +1 pour inclure la transaction courante

    # Z-score montant vs terminal
    terminal_stats = references["terminal_stats_train"]
    match = terminal_stats[terminal_stats["terminal_id"] == terminal_id]
    if not match.empty:
        amt_mean, amt_std = match.iloc[0]["amt_mean"], match.iloc[0]["amt_std"]
    else:
        amt_mean, amt_std = references["global_amt_stats"]["mean"], references["global_amt_stats"]["std"]
    montant_vs_moy_terminal = (transaction["amt"] - amt_mean) / amt_std

    # MCC risque
    mcc_risk = references["mcc_risk_train"]
    match_mcc = mcc_risk[mcc_risk["category"] == transaction["category"]]
    mcc_risque = match_mcc.iloc[0]["mcc_risque"] if not match_mcc.empty else references["default_mcc_risque"]

    # Features avancées
    montant_z_score_global = (transaction["amt"] - references["global_amt_stats"]["mean"]) / references["global_amt_stats"]["std"]
    montant_x_distance = transaction["amt"] * distance_client_tpe
    nuit_x_montant = is_nuit * transaction["amt"]

    # Risque par âge
    age_risk_map = references["age_risk_map"]
    match_age = age_risk_map[age_risk_map["age_porteur"] == age_porteur]
    age_risque = match_age.iloc[0]["age_risque"] if not match_age.empty else references["default_age_risque"]

    return {
        "amt": transaction["amt"],
        "heure_transaction": heure_transaction,
        "jour_semaine": jour_semaine,
        "mois": mois,
        "is_nuit": is_nuit,
        "is_weekend": is_weekend,
        "age_porteur": age_porteur,
        "distance_client_tpe": distance_client_tpe,
        "delta_temps_meme_carte": delta_temps_meme_carte,
        "freq_terminal_24h": freq_terminal_24h,
        "montant_vs_moy_terminal": montant_vs_moy_terminal,
        "mcc_risque": mcc_risque,
        "montant_z_score_global": montant_z_score_global,
        "montant_x_distance": montant_x_distance,
        "nuit_x_montant": nuit_x_montant,
        "age_risque": age_risque,
    }, cc_hash, terminal_id