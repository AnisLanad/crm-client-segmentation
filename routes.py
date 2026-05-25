# ─── Routes Flask ──────────────────────────────────────────────────────────────
# Blueprint regroupant toutes les routes de l'application.

import os
import shutil
import traceback
import pandas as pd
from datetime import datetime
from flask import Blueprint, render_template, request, jsonify

from config  import DATASET_FILE, BACKUP_FILE, ACTIONS
from pipeline import get_all_data, pipeline_complet
from charts   import generer_scatter, generer_pie, generer_elbow

bp = Blueprint("main", __name__)


# ── Vues ───────────────────────────────────────────────────────────────────────

@bp.route("/")
def index():
    return render_template("index.html")


# ── API : lecture ──────────────────────────────────────────────────────────────

@bp.route("/api/all_data")
def api_all_data():
    try:
        rfm, df_trans, nb_init, nb_clean, nb_clients = get_all_data()
        if rfm is None:
            return jsonify({"error": "Dataset non trouvé."})

        stats = {
            "transactions_initiales": nb_init,
            "transactions_nettoyees": nb_clean,
            "clients_uniques":        nb_clients,
            "total":      len(rfm),
            "champions":  int(len(rfm[rfm["Nom_Segment"] == "🏆 Champions"])),
            "vip":        int(len(rfm[rfm["Nom_Segment"] == "💎 Clients VIP"])),
            "reguliers":  int(len(rfm[rfm["Nom_Segment"] == "🟢 Clients réguliers"])),
            "perdus":     int(len(rfm[rfm["Nom_Segment"] == "🔴 Clients perdus"])),
            "revenu":     float(rfm["Monetary"].sum()),
        }

        segments_stats = {}
        for nom in ACTIONS:
            seg = rfm[rfm["Nom_Segment"] == nom]
            n   = len(seg)
            segments_stats[nom] = {
                "count":          int(n),
                "pct":            round(n / len(rfm) * 100, 1) if len(rfm) > 0 else 0,
                "recency_moy":    round(float(seg["Recency"].mean()),   1) if n > 0 else 0,
                "freq_moy":       round(float(seg["Frequency"].mean()), 1) if n > 0 else 0,
                "monetary_moy":   round(float(seg["Monetary"].mean()),  2) if n > 0 else 0,
                "monetary_total": round(float(seg["Monetary"].sum()),   2) if n > 0 else 0,
                "action":         ACTIONS[nom],
            }

        top_clients = {}
        for nom in ACTIONS:
            seg = rfm[rfm["Nom_Segment"] == nom]
            top = seg.sort_values("Monetary", ascending=False).head(10)
            top_clients[nom] = top[["CustomerID", "Recency", "Frequency", "Monetary"]].to_dict("records")

        df_trans["InvoiceDate"] = df_trans["InvoiceDate"].astype(str)
        dernieres_trans = (
            df_trans.sort_values("InvoiceDate", ascending=False)
            .head(20)[["InvoiceNo", "CustomerID", "Description", "Quantity", "UnitPrice", "InvoiceDate", "Country"]]
            .to_dict("records")
        )

        return jsonify({
            "stats":                 stats,
            "segments_stats":        segments_stats,
            "top_clients":           top_clients,
            "dernieres_transactions": dernieres_trans,
            "scatter_json":          generer_scatter(rfm),
            "pie_json":              generer_pie(rfm),
            "elbow_json":            generer_elbow(rfm),
        })

    except Exception as e:
        return jsonify({"error": f"Erreur système : {str(e)}", "trace": traceback.format_exc()})


# ── API : écriture ─────────────────────────────────────────────────────────────

@bp.route("/api/add_transaction", methods=["POST"])
def add_transaction():
    try:
        data = request.json
        if not data:
            return jsonify({"success": False, "message": "Requête invalide."})

        customer_id_raw = data.get("CustomerID")
        if customer_id_raw is None or str(customer_id_raw).strip() == "":
            return jsonify({"success": False, "message": "Customer ID manquant."})

        customer_id = float(customer_id_raw)
        unit_price  = float(data.get("UnitPrice", 0))
        quantity    = int(data.get("Quantity", 1))

        if unit_price <= 0:
            return jsonify({"success": False, "message": "Le prix doit être supérieur à 0."})
        if quantity <= 0:
            return jsonify({"success": False, "message": "La quantité doit être supérieure à 0."})

        nouvelle_transaction = {
            "InvoiceNo":   data.get("InvoiceNo", f"NEW{datetime.now().strftime('%Y%m%d%H%M%S')}"),
            "StockCode":   data.get("StockCode", "NEW"),
            "Description": data.get("Description", "Nouvelle transaction"),
            "Quantity":    quantity,
            "InvoiceDate": data.get("InvoiceDate", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            "UnitPrice":   unit_price,
            "CustomerID":  customer_id,
            "Country":     data.get("Country", "Unknown"),
        }

        df = pd.read_csv(DATASET_FILE, encoding="latin1") if os.path.exists(DATASET_FILE) else pd.DataFrame()
        df = pd.concat([df, pd.DataFrame([nouvelle_transaction])], ignore_index=True)
        df.to_csv(DATASET_FILE, index=False)

        rfm, _, _, _ = pipeline_complet(df)
        seg_match    = rfm[rfm["CustomerID"] == customer_id]["Nom_Segment"].values
        segment      = seg_match[0] if len(seg_match) > 0 else "Nouveau"

        return jsonify({"success": True, "message": f"Client #{int(customer_id)} classé : {segment}"})

    except (ValueError, TypeError) as e:
        return jsonify({"success": False, "message": f"Données invalides : {str(e)}"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Erreur serveur : {str(e)}"})


@bp.route("/api/add_transactions_bulk", methods=["POST"])
def add_transactions_bulk():
    try:
        data = request.json
        if not data:
            return jsonify({"success": False, "message": "Requête invalide."})

        transactions = data.get("transactions", [])
        if not transactions:
            return jsonify({"success": False, "message": "Aucune transaction fournie."})

        df = pd.read_csv(DATASET_FILE, encoding="latin1") if os.path.exists(DATASET_FILE) else pd.DataFrame()

        nouvelles_lignes = []
        for t in transactions:
            customer_id = float(t.get("CustomerID"))
            unit_price  = float(t.get("UnitPrice", 0))
            quantity    = int(t.get("Quantity", 1))
            if unit_price <= 0 or quantity <= 0:
                continue
            nouvelles_lignes.append({
                "InvoiceNo":   t.get("InvoiceNo", f"NEW{datetime.now().strftime('%Y%m%d%H%M%S')}"),
                "StockCode":   t.get("StockCode", "NEW"),
                "Description": t.get("Description", "Achat en lot"),
                "Quantity":    quantity,
                "InvoiceDate": t.get("InvoiceDate", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                "UnitPrice":   unit_price,
                "CustomerID":  customer_id,
                "Country":     t.get("Country", "Unknown"),
            })

        if not nouvelles_lignes:
            return jsonify({"success": False, "message": "Aucune transaction valide."})

        df = pd.concat([df, pd.DataFrame(nouvelles_lignes)], ignore_index=True)
        df.to_csv(DATASET_FILE, index=False)

        return jsonify({"success": True, "message": f"{len(nouvelles_lignes)} transaction(s) ajoutée(s)."})

    except (ValueError, TypeError) as e:
        return jsonify({"success": False, "message": f"Données invalides : {str(e)}"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Erreur serveur : {str(e)}"})


@bp.route("/api/reset")
def reset():
    if os.path.exists(BACKUP_FILE):
        shutil.copy(BACKUP_FILE, DATASET_FILE)
        return jsonify({"success": True, "message": "Jeu de données restauré."})
    return jsonify({"success": False, "message": "Aucune sauvegarde trouvée."})
