from pathlib import Path

import pandas as pd
from kagglehub.datasets import dataset_download

# ==========================================================
# DIRETÓRIO DOS DADOS
# ==========================================================

BASE_PATH = Path("app/data/raw")

BASE_PATH.mkdir(
    parents=True,
    exist_ok=True,
)

# ==========================================================
# ARQUIVOS DO DATASET
# ==========================================================

CSV_FILES = {

    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "category_translation": "product_category_name_translation.csv",

}


# ==========================================================
# DOWNLOAD
# ==========================================================

def download_dataset() -> None:

    """
    Faz o download do dataset do Kaggle.

    Caso o diretório já possua os arquivos,
    o KaggleHub simplesmente reutiliza o cache.
    """

    print("=" * 60)
    print("BAIXANDO DATASET DO OLIST")
    print("=" * 60)

    dataset_download(
        "olistbr/brazilian-ecommerce",
        output_dir=BASE_PATH,
    )

    print("Download concluído.")


# ==========================================================
# LEITURA DOS CSVs
# ==========================================================

def load_all_csvs() -> dict[str, pd.DataFrame]:

    """
    Lê todos os CSVs necessários para o ETL.
    """

    datasets = {}

    print("=" * 60)
    print("LENDO ARQUIVOS")
    print("=" * 60)

    for key, filename in CSV_FILES.items():

        path = BASE_PATH / filename

        if not path.exists():

            raise FileNotFoundError(

                f"\nArquivo não encontrado:\n{path}"

            )

        print(f"Carregando {filename}")

        datasets[key] = pd.read_csv(

            path,

            low_memory=False,

        )

        print(

            f"Linhas: {len(datasets[key]):,}"

        )

    print("=" * 60)

    return datasets