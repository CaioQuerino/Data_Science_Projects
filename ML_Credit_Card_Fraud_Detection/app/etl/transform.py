import pandas as pd
from sklearn.preprocessing import RobustScaler
from app.etl.extract import load_all_csvs

def preprocess_data(datasets: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Executa o tratamento e Feature Engineering no dataset de cartões.
    """
    df = datasets["creditcard"].copy()
    
    print("=" * 60)
    print("INICIANDO PRÉ-PROCESSAMENTO E FEATURE ENGINEERING")
    print("=" * 60)
    
    # 1. Feature Engineering: Escalonamento de Time e Amount
    # RobustScaler é ideal pois utiliza quartis, lidando melhor com outliers.
    scaler = RobustScaler()
    
    print("Redimensionando 'Amount' e 'Time'...")
    df['scaled_amount'] = scaler.fit_transform(df['Amount'].values.reshape(-1, 1))
    df['scaled_time'] = scaler.fit_transform(df['Time'].values.reshape(-1, 1))
    
    # Remove as colunas originais que não estão na escala correta
    df.drop(['Time', 'Amount'], axis=1, inplace=True)
    
    # Reorganiza para colocar as colunas escaladas no início (opcional, boa prática)
    scaled_amount = df['scaled_amount']
    scaled_time = df['scaled_time']
    df.drop(['scaled_amount', 'scaled_time'], axis=1, inplace=True)
    df.insert(0, 'scaled_amount', scaled_amount)
    df.insert(1, 'scaled_time', scaled_time)
    
    print(f"Formato final do dataset tratado: {df.shape}")
    print("=" * 60)
    
    return df

if __name__ == "__main__":
    # Executa o pipeline de Extração + Transformação para validação local
    dict_dfs = load_all_csvs()
    df_ready = preprocess_data(dict_dfs)
    
    # Validação rápida da escala
    print(df_ready[['scaled_amount', 'scaled_time']].describe())
