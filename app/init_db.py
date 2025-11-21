from app.core.database import engine, create_tables
from app.models.models import Base

def init_database():
    """Initialise la base de données en créant toutes les tables"""
    print("Création des tables...")
    create_tables()
    print("Tables créées avec succès!")

if __name__ == "__main__":
    init_database()