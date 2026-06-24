import pandas as pd
from typing import List, Dict


def alert_high_category_spending(df: pd.DataFrame) -> List[Dict[str, str]]:
    alerts = []
    monthly = df.copy()
    monthly["abs_amount"] = monthly["amount"].abs()
    category_avg = monthly[monthly["amount"] < 0].groupby("category")["abs_amount"].mean()
    current_month = monthly["month_year"].max()
    if pd.isna(current_month):
        return alerts

    current_data = monthly[(monthly["month_year"] == current_month) & (monthly["amount"] < 0)].copy()
    for category, group in current_data.groupby("category"):
        month_total = group["abs_amount"].sum()
        average = category_avg.get(category, 0)
        if average > 0 and month_total > 1.3 * average:
            alerts.append({
                "alert": "Gasto acima de 30% da média da categoria",
                "detail": f"A categoria {category} registrou R$ {month_total:.2f} no mês atual, acima da média de R$ {average:.2f}.",
            })
    return alerts


def alert_category_growth(df: pd.DataFrame) -> List[Dict[str, str]]:
    alerts = []
    if df.empty:
        return alerts

    monthly = df.copy()
    revenue_by_month = monthly.groupby(["month_year", "category"])["amount"].sum().abs().reset_index()
    months = sorted(revenue_by_month["month_year"].unique())
    if len(months) < 2:
        return alerts

    current_month = months[-1]
    previous_month = months[-2]
    current = revenue_by_month[revenue_by_month["month_year"] == current_month]
    previous = revenue_by_month[revenue_by_month["month_year"] == previous_month]

    for _, row in current.iterrows():
        previous_value = previous[previous["category"] == row["category"]]["amount"].sum()
        if previous_value > 0:
            increase = (row["amount"] - previous_value) / previous_value
            if increase >= 0.2:
                alerts.append({
                    "alert": "Categoria com aumento relevante no mês atual",
                    "detail": f"A categoria {row['category']} cresceu {increase * 100:.1f}% em relação ao mês anterior.",
                })
    return alerts


def alert_high_expense(df: pd.DataFrame) -> List[Dict[str, str]]:
    alerts = []
    expenses = df[df["amount"] < 0].copy()
    if expenses.empty:
        return alerts

    average = expenses["amount"].abs().mean()
    for _, row in expenses.iterrows():
        if abs(row["amount"]) > 3 * average:
            alerts.append({
                "alert": "Despesa muito alta em comparação com o histórico",
                "detail": f"Despesa de R$ {abs(row['amount']):.2f} em {row['date'].date()} é muito acima da média histórica de R$ {average:.2f}.",
            })
    return alerts


def alert_negative_monthly_balance(df: pd.DataFrame) -> List[Dict[str, str]]:
    alerts = []
    monthly = df.groupby("month_year")["amount"].sum().reset_index()
    negative_months = monthly[monthly["amount"] < 0]
    for _, row in negative_months.iterrows():
        alerts.append({
            "alert": "Saldo mensal negativo",
            "detail": f"O mês {row['month_year']} teve saldo negativo de R$ {row['amount']:.2f}.",
        })
    return alerts


def collect_alerts(df: pd.DataFrame) -> List[Dict[str, str]]:
    alerts = []
    alerts.extend(alert_high_category_spending(df))
    alerts.extend(alert_category_growth(df))
    alerts.extend(alert_high_expense(df))
    alerts.extend(alert_negative_monthly_balance(df))
    return alerts
