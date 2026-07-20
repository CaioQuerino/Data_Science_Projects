from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3

DB_PATH = "marketplace.db"

app = FastAPI(title="Marketplace Analytics API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/dashboard/stats")
def get_stats():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Total de pedidos (Usando id_fato como proxy para registros de venda, ou id_tempo/id_cliente se preferir)
    cursor.execute("""
        SELECT COUNT(id_cliente)
        FROM fato_vendas
    """)
    total_orders = cursor.fetchone()[0]

    # Receita total
    cursor.execute("""
        SELECT COALESCE(SUM(valor_total), 0)
        FROM fato_vendas
    """)
    total_revenue = cursor.fetchone()[0]

    # Ticket médio
    cursor.execute("""
        SELECT COALESCE(AVG(valor_total), 0)
        FROM fato_vendas
    """)
    average_ticket = cursor.fetchone()[0]

    # Total de clientes
    cursor.execute("""
        SELECT COUNT(DISTINCT id_cliente)
        FROM fato_vendas
    """)
    total_customers = cursor.fetchone()[0]

    conn.close()

    return {
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "average_ticket": round(average_ticket, 2),
        "total_customers": total_customers,
    }

@app.get("/api/dashboard/categories")
def get_categories():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            p.categoria,
            SUM(f.valor_total) as receita_total
        FROM fato_vendas f
        JOIN dim_produto p ON f.id_produto = p.id_produto
        GROUP BY p.categoria
        ORDER BY receita_total DESC
        LIMIT 10
    """)
    
    rows = cursor.fetchall()
    conn.close()

    return [{"name": row[0], "value": round(row[1], 2)} for row in rows]

@app.get("/api/dashboard/revenue-by-state")
def get_revenue_by_state():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            c.estado,
            SUM(f.valor_total) as receita_total
        FROM fato_vendas f
        JOIN dim_cliente c ON f.id_cliente = c.id_cliente
        GROUP BY c.estado
        ORDER BY receita_total DESC
    """)
    
    rows = cursor.fetchall()
    conn.close()

    return [{"state": row[0], "revenue": round(row[1], 2)} for row in rows]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
