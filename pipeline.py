# ─── Pipeline de données RFM ───────────────────────────────────────────────────
# Chargement du CSV, nettoyage, calcul RFM et clustering K-Means.

import os
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from config import DATASET_FILE, SEGMENT_LABELS


def charger_dataset() -> pd.DataFrame:
    """Charge le fichier CSV brut. Retourne un DataFrame vide si absent."""
    if os.path.exists(DATASET_FILE):
        return pd.read_csv(DATASET_FILE, encoding="latin1")
    return pd.DataFrame()


def pipeline_complet(df_transactions: pd.DataFrame):
    """
    Transforme les transactions brutes en table RFM segmentée.

    Retourne
    --------
    rfm : DataFrame
        Table client avec colonnes Recency, Frequency, Monetary, Nom_Segment.
    nb_init : int
        Nombre de transactions avant nettoyage.
    nb_clean : int
        Nombre de transactions après nettoyage.
    nb_clients : int
        Nombre de clients uniques.
    """
    # 1. Nettoyage
    df = df_transactions.copy()
    df = df.dropna(subset=["CustomerID"])
    df = df[df["Quantity"] > 0]
    df = df[df["UnitPrice"] > 0]
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], format="mixed", cache=False)
    df["TotalPrice"]  = df["Quantity"] * df["UnitPrice"]

    # 2. Calcul RFM
    reference_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = df.groupby("CustomerID").agg(
        Recency   = ("InvoiceDate", lambda x: (reference_date - x.max()).days),
        Frequency = ("InvoiceNo",   "nunique"),
        Monetary  = ("TotalPrice",  "sum"),
    ).reset_index()
    rfm["Monetary"] = rfm["Monetary"].round(2)

    # 3. Normalisation + K-Means
    scaler     = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm[["Recency", "Frequency", "Monetary"]])
    kmeans     = KMeans(n_clusters=4, random_state=42, n_init=10)
    rfm["Segment"] = kmeans.fit_predict(rfm_scaled)

    # 4. Attribution dynamique des labels (du meilleur segment au pire)
    cluster_means = rfm.groupby("Segment")[["Recency", "Frequency", "Monetary"]].mean()
    cluster_means["Rank_R"]    = cluster_means["Recency"].rank(ascending=False)   # bas = mieux
    cluster_means["Rank_F"]    = cluster_means["Frequency"].rank(ascending=True)  # haut = mieux
    cluster_means["Rank_M"]    = cluster_means["Monetary"].rank(ascending=True)   # haut = mieux
    cluster_means["RFM_Score"] = cluster_means[["Rank_R", "Rank_F", "Rank_M"]].sum(axis=1)
    cluster_means = cluster_means.sort_values("RFM_Score", ascending=False)

    mapping = {cid: label for cid, label in zip(cluster_means.index, SEGMENT_LABELS)}
    rfm["Nom_Segment"] = rfm["Segment"].map(mapping)

    return rfm, len(df_transactions), len(df), len(rfm)


def get_all_data():
    """
    Charge et traite le dataset complet.

    Retourne
    --------
    (rfm, df_transactions, nb_init, nb_clean, nb_clients)
    Tous à None si le fichier est absent.
    """
    df_transactions = charger_dataset()
    if df_transactions.empty:
        return None, None, None, None, None

    rfm, nb_init, nb_clean, nb_clients = pipeline_complet(df_transactions)
    return rfm, df_transactions, nb_init, nb_clean, nb_clients
