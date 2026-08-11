from app.database.connection import initialize_database
from app.config.settings import Settings

if __name__ == "__main__":
    print(initialize_database(Settings.from_env().database_path))
