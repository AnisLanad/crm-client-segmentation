# ─── Point d'entrée de l'application ──────────────────────────────────────────
# Crée l'application Flask, enregistre le blueprint et démarre le serveur.

import os
import shutil
from flask import Flask

from config import DATASET_FILE, BACKUP_FILE
from routes import bp

app = Flask(__name__)
app.register_blueprint(bp)

if __name__ == "__main__":
    if os.path.exists(DATASET_FILE) and not os.path.exists(BACKUP_FILE):
        shutil.copy(DATASET_FILE, BACKUP_FILE)
    app.run(debug=True, port=5000)
