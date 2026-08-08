"""
============================================================
CATÁLOGO DE MODELOS
============================================================

Responsável por disponibilizar todos os algoritmos de Machine
Learning suportados pelo projeto.

Algoritmos disponíveis:

✓ Logistic Regression
✓ Decision Tree
✓ Random Forest
✓ Extra Trees
✓ Gradient Boosting
✓ Hist Gradient Boosting
✓ AdaBoost
✓ Isolation Forest
✓ XGBoost (opcional)
✓ LightGBM (opcional)
✓ CatBoost (opcional)

============================================================
"""

from __future__ import annotations

from sklearn.linear_model import LogisticRegression

from sklearn.tree import DecisionTreeClassifier

from sklearn.ensemble import (
    RandomForestClassifier,
    ExtraTreesClassifier,
    GradientBoostingClassifier,
    HistGradientBoostingClassifier,
    AdaBoostClassifier,
    IsolationForest,
)

# ============================================================
# MODELOS
# ============================================================

MODELS = {

    "logistic_regression":

        LogisticRegression(

            max_iter=1000,

            random_state=42,

            class_weight="balanced",

        ),

    "decision_tree":

        DecisionTreeClassifier(

            random_state=42,

            class_weight="balanced",

        ),

    "random_forest":

        RandomForestClassifier(

            n_estimators=300,

            random_state=42,

            class_weight="balanced",

            n_jobs=-1,

        ),

    "extra_trees":

        ExtraTreesClassifier(

            n_estimators=300,

            random_state=42,

            class_weight="balanced",

            n_jobs=-1,

        ),

    "gradient_boosting":

        GradientBoostingClassifier(

            random_state=42,

        ),

    "hist_gradient_boosting":

        HistGradientBoostingClassifier(

            random_state=42,

        ),

    "adaboost":

        AdaBoostClassifier(

            random_state=42,

        ),

    "isolation_forest":

        IsolationForest(

            contamination="auto",

            random_state=42,

            n_jobs=-1,

        ),

}


# ============================================================
# OBTÉM UM MODELO
# ============================================================

def get_model(model_name: str):

    if model_name not in MODELS:

        raise ValueError(

            f"""
Modelo '{model_name}' não encontrado.

Modelos disponíveis:

{list_models()}
"""
        )

    return MODELS[model_name]


# ============================================================
# LISTAGEM
# ============================================================

def list_models():

    return sorted(MODELS.keys())


# ============================================================
# VERIFICA
# ============================================================

def model_exists(

    model_name: str,

) -> bool:

    return model_name in MODELS


# ============================================================
# EXIBE
# ============================================================

def print_available_models():

    print("=" * 60)

    print("MODELOS DISPONÍVEIS")

    print("=" * 60)

    for model in list_models():

        print(model)

    print("=" * 60)