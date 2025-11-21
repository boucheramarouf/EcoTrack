# EcoTrack API & Dashboard

## Présentation
EcoTrack est une API REST développée avec FastAPI pour le suivi d’indicateurs environnementaux locaux (qualité de l’air, émissions de CO2, consommation énergétique, collecte des déchets, etc.). Le projet propose une interface web moderne pour la visualisation des statistiques et la gestion des utilisateurs.

## Fonctionnalités principales
- Authentification JWT (inscription, connexion, gestion des rôles user/admin)
- Gestion complète des utilisateurs (CRUD, activation/désactivation, changement de rôle)
- Endpoints statistiques (moyennes, tendances, agrégations)
- Filtres avancés (dates, zones, type d’indicateur, pagination)
- Ingestion de données externes (CSV, API)
- Interface frontend unique (index.html) : dashboard, graphiques, gestion admin
- Sécurité et bonnes pratiques (CORS, validation Pydantic, ORM SQLAlchemy, migrations Alembic)

## Installation

### Prérequis
- Python 3.10+
- pip

### Installation des dépendances
```bash
pip install -r requirements.txt
```

### Initialisation de la base de données
```bash
python app/init_db.py
```

### Lancement du backend FastAPI
```bash
uvicorn app.main:app --reload
```
L’API sera disponible sur http://127.0.0.1:8000

### Lancement du frontend
Dans un autre terminal, à la racine du projet :
```bash
python -m http.server 5500
```
Puis ouvrez http://127.0.0.1:5500/index.html dans votre navigateur.

## Utilisation
- Inscription et connexion via le dashboard
- Visualisation des statistiques environnementales (graphiques dynamiques)
- Gestion des utilisateurs (admin)
- Déconnexion

## Structure du projet
```
mon_projet_fastapi/
├── app/
│   ├── api/endpoints/      # Endpoints FastAPI (auth, users, stats)
│   ├── core/               # Config, sécurité, base de données
│   ├── crud/               # Logique métier SQLAlchemy
│   ├── models/             # Modèles ORM
│   ├── schemas/            # Schémas Pydantic
│   ├── tests/              # Tests d’intégration
│   ├── utils/              # Import CSV, utilitaires
│   └── main.py             # Point d’entrée FastAPI
├── data/                   # Données externes (CSV)
├── alembic/                # Migrations DB
├── index.html              # Frontend unique
├── requirements.txt        # Dépendances Python
├── README.md               # Documentation
```

## Tests
Lancez les tests d’intégration avec :
```bash
pytest app/tests/
```

## Configuration CORS
Le backend autorise l’accès au frontend sur http://127.0.0.1:5500

## Remarques
- Pour la production, restreindre les origines CORS et sécuriser les accès admin.
- Les endpoints et la structure peuvent être adaptés selon les besoins spécifiques.

## Auteur
Projet réalisé par Bouchera Marouf.
