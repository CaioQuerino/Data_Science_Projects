from app.config.settings import Settings
from app.ml.train import train_from_database

if __name__ == "__main__":
    print(train_from_database(Settings.from_env().database_path))
