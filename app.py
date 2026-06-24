import streamlit as st
import pandas as pd

from database import initialize_database, save_transactions, load_transactions, load_all_transactions
from data_processing import clean_transactions
from charts import (
    chart_spending_by_category,
    chart_monthly_evolution,
    chart_top_expenses,
    chart_income_expense_comparison,
    chart_category_share,
)
from alerts import collect_alerts
from forecasting import forecast_next_month
from utils import DEFAULT_CATEGORY

st.set_page_config(
    page_title="Dashboard Financeiro Pessoal",
    page_icon="💰",
    layout="wide",
)

initialize_database()


def load_data(filters):
    return load_transactions(filters)


def show_empty_state():
    st.write("# Dashboard Financeiro Pessoal")
    st.warning(
        "Nenhum dado encontrado. Faça upload de um arquivo CSV de banco ou cartão de crédito para começar.")
    st.info(
        "O arquivo deve conter colunas de data, descrição e valor. A categoria pode ser adicionada ou será gerada automaticamente.")


def format_currency(value):
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def build_filters(df):
    st.sidebar.header("Filtros")
    today = pd.Timestamp.today().date()
    start_date = st.sidebar.date_input("Data inicial", value=df["date"].min().date() if not df.empty else today)
    end_date = st.sidebar.date_input("Data final", value=df["date"].max().date() if not df.empty else today)
    categories = ["Todos"] + sorted(df["category"].fillna(DEFAULT_CATEGORY).unique().tolist())
    category = st.sidebar.selectbox("Categoria", categories)
    tx_type = st.sidebar.selectbox("Tipo", ["Todos", "Receita", "Despesa"])
    min_amount = st.sidebar.number_input("Valor mínimo", value=float(df["amount"].min()) if not df.empty else 0.0)
    max_amount = st.sidebar.number_input("Valor máximo", value=float(df["amount"].max()) if not df.empty else 0.0)
    description = st.sidebar.text_input("Buscar descrição")
    return {
        "start_date": start_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "category": category,
        "type": tx_type,
        "min_amount": min_amount,
        "max_amount": max_amount,
        "description": description,
    }


def build_cards(df):
    total_receita = df[df["amount"] >= 0]["amount"].sum()
    total_despesa = df[df["amount"] < 0]["amount"].sum()
    saldo = total_receita + total_despesa
    maior_despesa = df[df["amount"] < 0]["amount"].min() if not df[df["amount"] < 0].empty else 0
    top_category = df[df["amount"] < 0].groupby("category")["amount"].sum().abs().idxmax() if not df[df["amount"] < 0].empty else "-"
    monthly_avg = df[df["amount"] < 0].groupby("month_year")["amount"].sum().abs().mean() if not df[df["amount"] < 0].empty else 0

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Receitas", format_currency(total_receita))
    col2.metric("Despesas", format_currency(abs(total_despesa)))
    col3.metric("Saldo", format_currency(saldo))
    col4.metric("Maior Despesa", format_currency(abs(maior_despesa)))
    col5.metric("Categoria com maior gasto", top_category)
    st.write("---")
    st.write(f"**Média mensal de gastos:** {format_currency(monthly_avg)}")


def render_charts(df):
    st.subheader("Gráficos")
    fig1 = chart_spending_by_category(df)
    if fig1 is not None:
        st.plotly_chart(fig1, use_container_width=True)

    col1, col2 = st.columns(2)
    fig2 = chart_monthly_evolution(df, "Despesa")
    fig3 = chart_monthly_evolution(df, "Receita")
    if fig2 is not None:
        col1.plotly_chart(fig2, use_container_width=True)
    if fig3 is not None:
        col2.plotly_chart(fig3, use_container_width=True)

    fig4 = chart_top_expenses(df)
    if fig4 is not None:
        st.plotly_chart(fig4, use_container_width=True)

    fig5 = chart_income_expense_comparison(df)
    if fig5 is not None:
        st.plotly_chart(fig5, use_container_width=True)

    fig6 = chart_category_share(df)
    if fig6 is not None:
        st.plotly_chart(fig6, use_container_width=True)


def show_summary(df):
    st.subheader("Resumo inteligente")
    if df.empty:
        st.write("Ainda não há dados para gerar o resumo financeiro.")
        return

    total_despesas = df[df["amount"] < 0]["amount"].abs().sum()
    category_spent = df[df["amount"] < 0].groupby("category")["amount"].sum().abs()
    top_category = category_spent.idxmax() if not category_spent.empty else "Nenhuma"
    top_share = (category_spent.max() / total_despesas * 100) if total_despesas > 0 else 0

    amount_current = df[df["month_year"] == df["month_year"].max()]["amount"].sum()
    prev_month = sorted(df["month_year"].unique())
    variation = 0
    if len(prev_month) >= 2:
        current = df[df["month_year"] == prev_month[-1]]["amount"].sum()
        previous = df[df["month_year"] == prev_month[-2]]["amount"].sum()
        if previous != 0:
            variation = (current - previous) / abs(previous) * 100

    forecast = forecast_next_month(df)
    st.markdown(f"- Sua maior categoria de gasto foi **{top_category}**, representando **{top_share:.0f}%** das despesas.")
    st.markdown(f"- Seus gastos {'aumentaram' if variation >= 0 else 'diminuíram'} **{abs(variation):.1f}%** em relação ao mês anterior.")
    st.markdown(f"- Sua previsão para o próximo mês indica saldo **{format_currency(forecast['next_saldo'])}**.")


def export_dataframe(df, filename):
    if df.empty:
        return None
    csv = df.to_csv(index=False).encode("utf-8-sig")
    return st.download_button(
        label=f"Exportar {filename} em CSV",
        data=csv,
        file_name=f"{filename}.csv",
        mime="text/csv",
    )


def main():
    st.title("Dashboard Financeiro Pessoal")
    st.write("Monitore sua vida financeira com importação de CSV, análise, alertas e previsão.")

    uploaded_file = st.file_uploader("Importar arquivo CSV", type=["csv"])
    all_data = load_all_transactions()

    if uploaded_file is not None:
        try:
            csv_data = pd.read_csv(uploaded_file, encoding="utf-8", sep=None, engine="python")
        except Exception:
            try:
                uploaded_file.seek(0)
                csv_data = pd.read_csv(uploaded_file, encoding="latin1", delimiter=";")
            except Exception as exc:
                st.error(f"Erro ao ler o arquivo CSV: {exc}")
                return

        try:
            cleaned, duplicates = clean_transactions(csv_data)
            result = save_transactions(cleaned)
            st.success(f"Importação concluída: {result['inserted']} transações inseridas, {result['skipped']} já existentes.")
            if not duplicates.empty:
                st.warning(f"Foram identificadas {len(duplicates)} transações duplicadas no arquivo.")
            all_data = load_all_transactions()
        except ValueError as exc:
            st.error(str(exc))
            return

    if all_data.empty:
        show_empty_state()
        return

    filters = build_filters(all_data)
    df = load_data(filters)

    if df.empty:
        st.warning("Nenhuma transação encontrada para os filtros selecionados. Ajuste os filtros para ver resultados.")
        return

    build_cards(df)
    render_charts(df)

    st.subheader("Alertas financeiros")
    alerts = collect_alerts(df)
    if alerts:
        for alert in alerts:
            st.error(f"{alert['alert']}: {alert['detail']}")
    else:
        st.success("Nenhum alerta crítico encontrado no período selecionado.")

    show_summary(df)

    st.subheader("Exportação")
    export_dataframe(df, "dados_filtrados")
    summary = pd.DataFrame([{
        "Indicador": "Saldo total",
        "Valor": format_currency(df["amount"].sum()),
    }])
    export_dataframe(summary, "resumo_financeiro")
    if alerts:
        alerts_df = pd.DataFrame(alerts)
        export_dataframe(alerts_df, "alertas_financeiros")

    st.subheader("Tabela de transações")
    st.dataframe(df.sort_values(by="date", ascending=False).reset_index(drop=True))


if __name__ == "__main__":
    main()
