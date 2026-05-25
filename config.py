# ─── Configuration centrale ────────────────────────────────────────────────────
# Toutes les constantes partagées entre les modules du projet.

DATASET_FILE = "online_retail.csv"
BACKUP_FILE  = "online_retail_backup.csv"

# Palette identique aux variables CSS du dashboard
COULEURS = {
    "🏆 Champions":         "#f59e0b",
    "💎 Clients VIP":       "#3b82f6",
    "🟢 Clients réguliers": "#10b981",
    "🔴 Clients perdus":    "#ef4444",
}

ACTIONS = {
    "🏆 Champions":         "Programme fidélité VIP · Offres exclusives · Invitation événements",
    "💎 Clients VIP":       "Gestionnaire dédié · Remises volume · Contrat cadre",
    "🟢 Clients réguliers": "Campagnes upselling · Bons de réduction · Newsletter",
    "🔴 Clients perdus":    "Email réactivation · Offre de retour · Enquête satisfaction",
}

SEGMENT_LABELS = list(ACTIONS.keys())
