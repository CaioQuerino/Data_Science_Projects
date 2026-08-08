import pandas as pd
from sqlalchemy import text
from app.database import engine

def load_data_to_sqlite(df: pd.DataFrame, table_name: str = "cleaned_transactions") -> None:
    """
    Persiste o DataFrame transformado no banco SQLite utilizando o engine do projeto.
    
    Aplica otimizações de transação em lote (bulk insert) para garantir alta 
    performance mesmo com mais de 284 mil registros.
    """
    print("=" * 60)
    print(f"PERSISTINDO DADOS NO SQLITE ➔ TABELA: {table_name}")
    print("=" * 60)
    
    try:
        # Abrimos um bloco de contexto com transação integrada usando o seu engine
        with engine.begin() as conn:
            
            # Otimização específica do SQLite para ganho de velocidade em escritas massivas
            conn.execute(text("PRAGMA synchronous = OFF"))
            conn.execute(text("PRAGMA journal_mode = MEMORY"))
            
            # Persistência performática do Pandas aproveitando a conexão ativa
            df.to_sql(
                name=table_name,
                con=conn,
                if_exists="replace",  
                index=False,         
                chunksize=35000    
            )
            
        print(f"Sucesso! {len(df):,} linhas foram integradas ao {engine.url.database}.")
        print("=" * 60)
        
    except Exception as e:
        print(f"Erro crítico durante a carga de dados no SQLite: {e}")
        print("=" * 60)
        raise e
