import plotly.express as px
import pandas as pd


def chart_spending_by_category(df: pd.DataFrame):
    category_data = df[df["amount"] < 0].copy()
    category_data["abs_amount"] = category_data["amount"].abs()
    summary = category_data.groupby("category")["abs_amount"].sum().reset_index().sort_values("abs_amount", ascending=False)
    if summary.empty:
        return None
    fig = px.bar(summary, x="category", y="abs_amount", title="Gastos por Categoria", labels={"abs_amount": "Valor (R$)", "category": "Categoria"})
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), xaxis_tickangle=-45)
    return fig


def chart_monthly_evolution(df: pd.DataFrame, kind: str):
    if kind not in ["Receita", "Despesa"]:
        raise ValueError("Tipo inválido para gráfico de evolução mensal.")
    data = df[df["type"] == kind].copy()
    if data.empty:
        return None
    data["month_year"] = pd.to_datetime(data["month_year"] + "-01")
    summary = data.groupby("month_year")["amount"].sum().reset_index()
    if kind == "Despesa":
        summary["amount"] = summary["amount"].abs()
    fig = px.line(summary, x="month_year", y="amount", title=f"Evolução Mensal de {kind}s", labels={"amount": "Valor (R$)", "month_year": "Mês"})
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
    return fig


def chart_top_expenses(df: pd.DataFrame):
    expenses = df[df["amount"] < 0].copy()
    if expenses.empty:
        return None
    expenses["abs_amount"] = expenses["amount"].abs()
    top = expenses.nlargest(10, "abs_amount").sort_values("abs_amount", ascending=True)
    fig = px.bar(top, x="abs_amount", y="description", orientation="h", title="Top 10 Maiores Despesas", labels={"abs_amount": "Valor (R$)", "description": "Descrição"})
    fig.update_layout(margin=dict(l=120, r=20, t=40, b=20))
    return fig


def chart_income_expense_comparison(df: pd.DataFrame):
    summary = df.groupby("month_year").agg(
        receitas=("amount", lambda x: x[x >= 0].sum()),
        despesas=("amount", lambda x: abs(x[x < 0].sum())),
    ).reset_index()
    if summary.empty:
        return None
    fig = px.line(summary, x="month_year", y=["receitas", "despesas"], title="Receitas x Despesas por Mês", labels={"value": "Valor (R$)", "month_year": "Mês", "variable": "Tipo"})
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
    return fig


def chart_category_share(df: pd.DataFrame):
    category_data = df[df["amount"] < 0].copy()
    category_data["abs_amount"] = category_data["amount"].abs()
    summary = category_data.groupby("category")["abs_amount"].sum().reset_index().sort_values("abs_amount", ascending=False)
    if summary.empty:
        return None
    fig = px.pie(summary, names="category", values="abs_amount", title="Distribuição Percentual dos Gastos por Categoria")
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
    return fig
