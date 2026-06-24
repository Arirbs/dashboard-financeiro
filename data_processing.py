import pandas as pd
from pandas import DataFrame
from typing import Tuple
from utils import DEFAULT_CATEGORY, normalize_columns, safe_parse_date, safe_parse_amount, categorize_description, transaction_hash

REQUIRED_COLUMNS = ["date", "description", "amount"]


def clean_transactions(df: DataFrame) -> Tuple[DataFrame, DataFrame]:
    df = normalize_columns(df)
    df = df.rename(columns=lambda x: str(x).strip())

    if "date" not in df.columns or "amount" not in df.columns:
        raise ValueError("O CSV deve conter pelo menos colunas de data e valor.")

    df["date"] = df["date"].apply(safe_parse_date)
    df["amount"] = df["amount"].apply(safe_parse_amount)
    df["description"] = df.get("description", "").fillna("")

    if "category" not in df.columns:
        df["category"] = df["description"].apply(categorize_description)
    else:
        df["category"] = df["category"].fillna("").replace("", None)
        df.loc[df["category"].isna(), "category"] = df.loc[df["category"].isna(), "description"].apply(categorize_description)

    df = df.dropna(subset=["date", "amount"])
    df = df[~df["description"].astype(str).str.strip().eq("") | ~df["amount"].isna()]
    df = df.sort_values("date").reset_index(drop=True)

    df["month_year"] = df["date"].dt.to_period("M").astype(str)
    df["type"] = df["amount"].apply(lambda x: "Receita" if x >= 0 else "Despesa")
    df["amount"] = df["amount"].astype(float)
    df["category"] = df["category"].fillna(DEFAULT_CATEGORY)
    df["category"] = df["category"].astype(str).replace({"": DEFAULT_CATEGORY})

    df["hash"] = df.apply(lambda row: transaction_hash(row), axis=1)

    duplicated = df[df.duplicated(subset=["hash"], keep=False)]
    unique_df = df.drop_duplicates(subset=["hash"]).reset_index(drop=True)
    return unique_df, duplicated


def summarize_transactions(df: DataFrame) -> DataFrame:
    grouped = df.groupby("month_year").agg(
        receitas=("amount", lambda x: x[x >= 0].sum()),
        despesas=("amount", lambda x: x[x < 0].sum()),
        saldo=("amount", "sum"),
    )
    grouped["despesas"] = grouped["despesas"].abs()
    grouped = grouped.reset_index()
    return grouped
