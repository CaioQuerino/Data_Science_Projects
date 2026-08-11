from __future__ import annotations

from datetime import datetime, timezone

import streamlit as st

from app.config.settings import Settings
from app.database.connection import initialize_database
from app.database.models import MealPeriod
from app.database.repositories.configuration import ConfigurationRepository
from app.database.repositories.foods import FoodRepository
from app.database.repositories.users import UserRepository
from app.domain.glucose.service import GlucoseService
from app.domain.insulin.service import InsulinService
from app.domain.meals.service import MealService
from app.ml.predict import predict_latest
from app.ml.train import train_from_database
from app.services.analytics import AnalyticsService
from app.services.nutrition_service import NutritionService


settings = Settings.from_env()
initialize_database(settings.database_path)
user_id = int(UserRepository(settings.database_path).ensure_default()["id"])

st.set_page_config(page_title="Diabetes Personal Analytics", page_icon=None, layout="wide")
st.title("Diabetes Personal Analytics")
st.caption("Registro e análise pessoal com histórico local em SQLite")
st.warning("Os cálculos de insulina e as previsões são resultados matemáticos/estatísticos para análise pessoal, não prescrição médica. Confirme decisões clínicas com sua equipe de saúde.")

tab_dashboard, tab_glucose, tab_meal, tab_insulin, tab_ml, tab_config = st.tabs(["Visão geral", "Glicemia", "Refeições e alimentos", "Insulina e IOB", "Análise e ML", "Configuração"])

def iso_from_widget(date_value, time_value):
    return datetime.combine(date_value, time_value).replace(tzinfo=timezone.utc).isoformat()

with tab_dashboard:
    glucose_rows = GlucoseService(settings.database_path).history(20)
    insulin_rows = InsulinService(settings.database_path).history(20)
    meals = MealService(settings.database_path).list_meals(20)
    c1, c2, c3 = st.columns(3)
    c1.metric("Glicemias recentes", len(glucose_rows))
    c2.metric("Refeições recentes", len(meals))
    c3.metric("Aplicações recentes", len(insulin_rows))
    if glucose_rows:
        st.subheader("Histórico de glicemia")
        st.line_chart({"Glicose (mg/dL)": [row["glucose_mg_dl"] for row in reversed(glucose_rows)]})
        st.dataframe([dict(row) for row in glucose_rows], use_container_width=True)
    else:
        st.info("Comece registrando uma glicemia na aba correspondente.")

with tab_glucose:
    st.subheader("Registrar glicemia")
    with st.form("glucose_form"):
        value = st.number_input("Glicose (mg/dL)", min_value=1.0, max_value=1000.0, value=110.0)
        date_value = st.date_input("Data")
        time_value = st.time_input("Hora")
        source = st.selectbox("Fonte", ["manual", "sensor", "import"])
        context = st.text_input("Contexto (opcional)")
        if st.form_submit_button("Registrar"):
            record_id = GlucoseService(settings.database_path).register(value, iso_from_widget(date_value, time_value), source, context)
            st.success(f"Registro #{record_id} salvo.")

with tab_meal:
    st.subheader("Consultar alimentos e montar refeição")
    nutrition = NutritionService(settings.database_path)
    query = st.text_input("Buscar alimento na USDA FoodData Central")
    if st.button("Buscar", key="search_food"):
        try:
            results = nutrition.search_and_cache(query)
            st.session_state["food_results"] = results
        except Exception as exc:
            st.error(str(exc))
    results = st.session_state.get("food_results", [])
    if results:
        for result in results:
            st.write(f"**{result['name']}** — C {result['carbohydrates_g']:.1f} g | P {result['protein_g']:.1f} g | G {result['fat_g']:.1f} g")
            st.caption(f"Porção: {result['serving_description']} | Fibras {result['fiber_g']:.1f} g | {result['calories_kcal']:.0f} kcal")
    st.divider()
    with st.form("meal_form"):
        meal_date = st.date_input("Data da refeição", key="meal_date")
        meal_time = st.time_input("Hora da refeição", key="meal_time")
        period = st.selectbox("Período alimentar", list(MealPeriod.values()))
        premeal = st.number_input("Glicose antes da refeição (mg/dL, opcional)", min_value=0.0, max_value=1000.0, value=0.0)
        notes = st.text_area("Observações")
        selected_foods = st.multiselect("Alimentos locais/API", options=[(row["id"], row["name"]) for row in FoodRepository(settings.database_path).search_local("")], format_func=lambda x: x[1])
        if st.form_submit_button("Criar refeição"):
            service = MealService(settings.database_path)
            meal_id = service.create_meal(iso_from_widget(meal_date, meal_time), period, premeal or None, notes or None)
            for food_id, _ in selected_foods:
                service.add_item(meal_id, food_id, 1)
            st.success(f"Refeição #{meal_id} salva com {len(selected_foods)} item(ns).")
            st.json({"totais": service.get_meal(meal_id)["totals"].__dict__})

with tab_insulin:
    st.subheader("Registrar aplicação e consultar IOB")
    with st.form("insulin_form"):
        units = st.number_input("Unidades", min_value=0.01, max_value=200.0, value=1.0)
        insulin_date = st.date_input("Data", key="insulin_date")
        insulin_time = st.time_input("Hora", key="insulin_time")
        insulin_type = st.selectbox("Tipo", ["rapid", "short", "basal", "other"])
        if st.form_submit_button("Registrar aplicação"):
            record_id = InsulinService(settings.database_path).register(units, iso_from_widget(insulin_date, insulin_time), insulin_type)
            st.success(f"Aplicação #{record_id} salva.")
    at = st.text_input("Instante para estimar IOB (ISO 8601)", value=datetime.now(timezone.utc).isoformat())
    if st.button("Calcular IOB"):
        try:
            st.metric("IOB estimada (U)", InsulinService(settings.database_path).iob_at(at))
            st.caption("Estimativa linear configurável pelo tempo de ação armazenado; não substitui orientação clínica.")
        except Exception as exc:
            st.error(str(exc))

with tab_ml:
    st.subheader("Impacto histórico e baseline temporal")
    impacts = AnalyticsService(settings.database_path).historical_macro_impact()
    if impacts:
        st.dataframe(impacts, use_container_width=True)
    else:
        st.info("São necessários registros de refeições e glicemias antes/depois para estimar impacto histórico.")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Treinar baseline temporal"):
            try:
                metadata = train_from_database(settings.database_path)
                st.success("Modelo treinado sem embaralhamento temporal.")
                st.json(metadata)
            except Exception as exc:
                st.error(str(exc))
    with col2:
        if st.button("Prever +60 min"):
            try:
                result = predict_latest(settings.database_path)
                st.metric("Glicose estimada", f"{result['prediction_glucose_mg_dl']:.1f} mg/dL")
                st.caption("Previsão estatística baseada no baseline treinado e no histórico disponível.")
            except Exception as exc:
                st.error(str(exc))

with tab_config:
    st.subheader("Parâmetros configuráveis")
    repository = ConfigurationRepository(settings.database_path)
    config = repository.describe(user_id)
    with st.form("configuration_form"):
        target = st.number_input("Alvo glicêmico (mg/dL)", min_value=1.0, value=float(config["target_glucose_mg_dl"]))
        sensitivity = st.number_input("Fator de sensibilidade (mg/dL/U)", min_value=0.1, value=float(config["sensitivity_mg_dl_per_u"]))
        default_ic = st.number_input("Relação I:C padrão (g/U)", min_value=0.1, value=float(config["default_ic_ratio_g_per_u"]))
        iob_hours = st.number_input("Duração usada para IOB (h)", min_value=0.1, max_value=12.0, value=float(config["iob_duration_hours"]))
        ratios = {}
        for period in MealPeriod.values():
            ratios[period] = st.number_input(f"I:C — {period} (g/U)", min_value=0.1, value=float(config["period_ratios"].get(period, default_ic)), key=f"ratio_{period}")
        if st.form_submit_button("Salvar configuração"):
            repository.update(user_id, target, sensitivity, default_ic, iob_hours, ratios)
            st.success("Configuração salva.")
