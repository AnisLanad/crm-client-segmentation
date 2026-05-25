# CRM Dynamique — Segmentation RFM K-Means 🎯

Une application Web complète qui permet la segmentation automatique des clients à l'aide de l'algorithme de Machine Learning **K-Means** sur des données e-commerce. L'interface propose un dashboard interactif pour observer les KPIs et faire des simulations (ajouts, achats en masse, reset).

## Structure du Projet

- `app.py` : Backend Flask qui nettoie les données, applique l'algorithme K-Means via `scikit-learn` pour segmenter les clients RFM.
- `templates/index.html` : Frontend avec HTML, CSS et JavaScript, utilisant `Plotly.js` pour la visualisation des données et les graphiques (Scatter, Pie, Coude).
- `online_retail.csv` : (Requis) Le dataset contenant les informations du commerce en ligne avec des colonnes `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, et `Country`.

## Fonctionnalités Principales

- **Dashboard Global** : Calcul dynamique du RFM, K-Means avec `k=4` (Champions, VIP, Réguliers, Perdus).
- **Graphiques** : Visualisations de dispersion (Scatter Plot), Camembert, Graphique de Validation du Coude.
- **Détails des Segments** : Liste déroulante / Table des Top 10 clients de chaque segment, KPIs (Récence, Fréquence, Panier Moyen).
- **Simulation** : 
  - Formulaire d'ajout d'une transaction unique
  - Formulaire pour simuler plusieurs achats d'un coup (Idéal pour vérifier si la transition d'un segment à l'autre se fait bien)
- **Reset interactif** : Rétablir les données par défaut aux valeurs du fichier initial.

## Prérequis

1. Python 3.8+
2. Flask
3. Pandas
4. Scikit-learn
5. Plotly

Installation des dépendances :

```bash
pip install flask pandas numpy scikit-learn plotly
```

Lancement :

```bash
python app.py
```

Rendez-vous sur http://127.0.0.1:5000.