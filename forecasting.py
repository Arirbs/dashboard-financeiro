import pandas as pd


def moving_average_forecast(df: pd.DataFrame, kind: str, months: int = 3) -> float:
    if kind not in ["Receita", "Despesa"]:
        raise ValueError("Tipo inválido para previsão.")
    monthly = df.copy()
    monthly["month_year"] = pd.to_datetime(monthly["month_year"] + "-01")
    monthly = monthly[monthly["type"] == kind]
    if monthly.empty:
        return 0.0

    summary = monthly.groupby("month_year")["amount"].sum().reset_index()
    summary = summary.sort_values("month_year")
    if len(summary) < 1:
        return 0.0

    recent = summary.tail(months)
    if kind == "Despesa":
        recent["amount"] = recent["amount"].abs()
    return float(recent["amount"].mean())


def forecast_next_month(df: pd.DataFrame) -> dict:
    receita_prev = moving_average_forecast(df, "Receita")
    despesa_prev = moving_average_forecast(df, "Despesa")
    saldo_prev = receita_prev - despesa_prev
    return {
        "next_receita": receita_prev,
        "next_despesa": despesa_prev,
        "next_saldo": saldo_prev,
    }
