import pandas as pd
from pathlib import Path

BASE_PATH = Path("app/data/raw")

csv_s = [
    {
        "path_order_payment": "olist_order_payments_dataset.csv",
        "path_products": "olist_products_dataset.csv",
        "path_order_items": "olist_order_items_dataset.csv",
        "path_customers": "olist_customers_dataset.csv",
        "path_orders": "olist_orders_dataset.csv",
        "path_reviews": "olist_order_reviews_dataset.csv"
    }
]

def load_csv(name_csv: str, csv_list: list = csv_s) -> pd.DataFrame :
    for csv_dict in csv_list : 
        if name_csv in csv_dict:
            df = pd.read_csv(BASE_PATH / csv_dict[name_csv])
            return df

def get_max_sele() -> pd.DataFrame : 
    df_max_sele: pd.DataFrame = load_csv("path_order_payment")
    product_max_sale: pd.DataFrame = df_max_sele.loc[df_max_sele["payment_value"].idxmax()]
    return product_max_sale

def get_max_category_sele() -> str:
    df_payments: pd.DataFrame  = load_csv("path_order_payment")
    df_items: pd.DataFrame  = load_csv("path_order_items")
    df_products: pd.DataFrame  = load_csv("path_products")
    
    df_merged: pd.DataFrame = df_payments.merge(df_items, on="order_id")
    df_merged: pd.DataFrame = df_merged.merge(df_products, on="product_id")
    
    category_sales: pd.Series[any] = df_merged.groupby("product_category_name")["payment_value"].sum()
    
    max_category: (int | str) = category_sales.idxmax()
    max_value = category_sales.max()
    
    return f"Categoria mais vendida: {max_category} (Total: R$ {max_value:,.2f})"

def get_customer_retention() -> str :
    df_customers: pd.DataFrame = load_csv("path_customers")
    
    order_counts: pd.Series[int] = df_customers["customer_unique_id"].value_counts()
    
    total_customers: int = len(order_counts)
    returning_customers: int = (order_counts > 1).sum()
    retention_rate: float = (returning_customers / total_customers) * 100
    
    return f"Taxa de Retenção: {retention_rate:.2f}% ({returning_customers} de {total_customers} clientes retornaram)"

def get_top_states_revenue() -> pd.Series :
    df_payments: pd.DataFrame = load_csv("path_order_payment")
    df_orders: pd.DataFrame = load_csv("path_orders")
    df_customers: pd.DataFrame = load_csv("path_customers")
    
    df_merged: pd.DataFrame = df_payments.merge(df_orders, on="order_id")
    df_merged: pd.DataFrame = df_merged.merge(df_customers, on="customer_id")
    
    state_revenue: pd.Series = df_merged.groupby("customer_state")["payment_value"].sum().sort_values(ascending=False)
    
    return state_revenue.head(5)

def check_delivery_vs_reviews() -> str :
    df_orders = load_csv("path_orders").copy()
    df_reviews = load_csv("path_reviews")
    
    df_orders["order_delivered_customer_date"] = pd.to_datetime(df_orders["order_delivered_customer_date"])
    df_orders["order_estimated_delivery_date"] = pd.to_datetime(df_orders["order_estimated_delivery_date"])
    
    df_orders["days_late"] = (df_orders["order_delivered_customer_date"] - df_orders["order_estimated_delivery_date"]).dt.days
    
    df_analysis = df_orders.merge(df_reviews, on="order_id")
    
    df_analysis["is_late"] = df_analysis["days_late"] > 0
    
    avg_scores = df_analysis.groupby("is_late")["review_score"].mean()
    
    df_corr = df_analysis.dropna(subset=["days_late", "review_score"])
    correlation = df_corr["days_late"].corr(df_corr["review_score"])
    
    result = (
        f"Nota média NO PRAZO: {avg_scores[False]:.2f}\n"
        f"Nota média COM ATRASO: {avg_scores[True]:.2f}\n"
        f"Correlação linear (Dias de atraso vs Nota): {correlation:.2f}"
    )
    return result

print("--- 1. Registro do maior pagamento individual ---")
print(get_max_sele())

print("\n--- 2. Categoria que acumulou o maior valor em vendas ---")
print(get_max_category_sele())

print("--- 3. RETENÇÃO DE CLIENTES ---")
print(get_customer_retention())

print("\n--- 4. TOP 5 ESTADOS EM RECEITA ---")
print(get_top_states_revenue())

print("\n--- 5. IMPACTO DO TEMPO DE ENTREGA NAS AVALIAÇÕES ---")
print(check_delivery_vs_reviews())