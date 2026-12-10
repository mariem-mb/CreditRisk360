# CREDITRISK 360

Application pédagogique de gestion du risque de crédit.

## Fonctionnalités
- Tableau de bord portefeuille
- Scoring et rating pédagogique à partir de ratios financiers
- Calculateur ECL : PoD × LGD × EAD
- Gestion des emprunteurs (ajout, modification, suppression)
- Stress testing et simulateur What-if
- Credit Risk Insights calculés à partir des données
- Export PDF et CSV

## Installation
1. Installer Python 3.10 ou supérieur.
2. Ouvrir un terminal dans le dossier `creditrisk360`.
3. Créer un environnement virtuel (recommandé) :
   - Windows : `python -m venv .venv`
   - Windows : `.venv\\Scripts\\activate`
4. Installer les dépendances :
   `pip install -r requirements.txt`
5. Lancer l'application :
   `streamlit run app.py`
6. Ouvrir l'adresse locale affichée dans le terminal (généralement http://localhost:8501).

## Important
Les données de départ sont fictives. Le scoring, les seuils de rating et les probabilités de défaut sont des hypothèses pédagogiques, non une notation officielle ou un modèle bancaire validé.
