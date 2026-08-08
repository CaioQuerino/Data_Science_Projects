"""
============================================================
FASTAPI APPLICATION
============================================================

API REST para detecção de fraudes em cartões de crédito.

Autor: Caio Querino
Projeto: ML Credit Card Fraud Detection

============================================================
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router


# ============================================================
# APPLICATION
# ============================================================

app = FastAPI(

    title="ML Credit Card Fraud Detection API",

    description="""
REST API para inferência de fraudes utilizando
Machine Learning.

Principais funcionalidades:

• Predição de fraude

• Predição em lote

• Consulta de métricas

• Informações do modelo

• Health Check
""",

    version="1.0.0",

    docs_url="/docs",

    redoc_url="/redoc",

    openapi_url="/openapi.json",

)


# ============================================================
# CORS
# ============================================================

app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],

)


# ============================================================
# ROUTES
# ============================================================

app.include_router(
    router,
    prefix="/api/v1",
    tags=["Fraud Detection"],
)


# ============================================================
# ROOT
# ============================================================

@app.get(
    "/",
    tags=["Root"],
)
def root():

    return {

        "application": "ML Credit Card Fraud Detection",

        "version": "1.0.0",

        "status": "running",

        "documentation": "/docs",

        "openapi": "/openapi.json",

    }