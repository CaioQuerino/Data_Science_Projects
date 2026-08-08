from app.create_tables import create_tables
from app.etl.extract import (download_dataset,load_all_csvs,)
from app.etl.transform import preprocess_data
from app.etl.load import load_data_to_sqlite
from app.etl.save_processed import save_processed_dataframe

def run_pipeline() -> None:
    print("::: INICIANDO PIPELINE COMPLETO DE DADOS (ETL) :::\n")
    
    # 1. Garante que o banco SQLite existe e as tabelas estão sincronizadas com o Model
    print("Verificando estrutura do banco de dados...")
    create_tables()
    
    # 2. Extração: Garante o download e carrega o arquivo bruto
    download_dataset()
    raw_datasets = load_all_csvs()
    
    # 3. Transformação: Escalonamento de Time e Amount (Feature Engineering)
    processed_df = preprocess_data(raw_datasets)
    
    # 4. Carga: Salva o DataFrame final na tabela 'cleaned_transactions'
    load_data_to_sqlite(processed_df)

    save_processed_dataframe(processed_df, "cleaned_transactions")
    
    print("\n::: PIPELINE EXECUTADO COM SUCESSO! :::")

if __name__ == "__main__":
    run_pipeline()
