from pathlib import Path
from datetime import datetime
import pandas as pd

PROCESSED_PATH = Path("app/data/processed")

def save_processed_dataframe(df: pd.DataFrame, filename: str) -> None:
    """ Salva o CSV dentro de uma subpasta com a data atual. """
    process_date = datetime.now().strftime("%Y-%m-%d")
    
    daily_path = PROCESSED_PATH / process_date
    daily_path.mkdir(parents=True, exist_ok=True)
    
    file_path = daily_path / f"{filename}_{process_date}.csv"
    
    df.to_csv(file_path, index=False, encoding="utf-8-sig")
    print(f"[OK] Arquivo salvo: {file_path}")
