from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.database import create_tables
from app.core.config import settings
from app.utils.csv_importer import import_all_data, force_import_data

from app.models.models import Indicator, Zone, Source
from app.api.endpoints import users, auth , stats

@asynccontextmanager
async def lifespan(app: FastAPI): 
    print(" Démarrage de l'application EcoTrack...")
    
    create_tables()
    print("Tables créées avec succès!")
    
    print(" Vérification et import des données...")
    import_result = import_all_data()
    
    if import_result["status"] == "success":
        print(f"{import_result['imported']} indicateurs importés avec succès!")
    elif import_result["status"] == "skipped":
        print(" Import ignoré (données déjà présentes)")
    else:
        print(f" Erreur lors de l'import: {import_result['message']}")
    
    yield
    
    print(" Arrêt de l'application EcoTrack...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(auth.router)
app.include_router(stats.router)

@app.get("/")
def read_root():
    return {"message": "Bienvenue sur EcoTrack API!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/admin/import-data")
def admin_import_data(force: bool = False):
    """Endpoint admin pour importer les données CSV"""
    try:
        if force:
            result = force_import_data()
        else:
            result = import_all_data()
        return result
    except Exception as e:
        return {
            "status": "error", 
            "message": f"Erreur lors de l'import: {str(e)}"
        }

@app.get("/admin/database-status")
def get_database_status():
    """Vérifie l'état de la base de données"""
    from app.utils.csv_importer import CSVImporter
    importer = CSVImporter()
    
    total_indicators = importer.db.query(Indicator).count()
    total_zones = importer.db.query(Zone).count()
    total_sources = importer.db.query(Source).count()
    
    return {
        "total_indicators": total_indicators,
        "total_zones": total_zones,
        "total_sources": total_sources,
        "is_empty": total_indicators == 0
    }

@app.get("/admin/sources")
def get_sources():
    """Liste toutes les sources de données"""
    from app.utils.csv_importer import CSVImporter
    importer = CSVImporter()
    
    sources = importer.db.query(Source).all()
    
    return {
        "total_sources": len(sources),
        "sources": [
            {
                "id": source.id,
                "name": source.name,
                "description": source.description,
                "data_format": source.data_format,
                "update_frequency": source.update_frequency,
                "created_at": source.created_at.isoformat() if source.created_at else None
            }
            for source in sources
        ]
    }