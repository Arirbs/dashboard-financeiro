import pandas as pd
import numpy as np
import hashlib
from typing import Dict, Optional

COLUMN_MAP = {
    "data": "date",
    "date": "date",
    "Data": "date",
    "descrição": "description",
    "descricao": "description",
    "description": "description",
    "valor": "amount",
    "amount": "amount",
    "Valor": "amount",
    "categoria": "category",
    "category": "category",
}

CATEGORY_KEYWORDS = {
    "Alimentação": ["restaurante", "mcdonald", "uber eats", "ifood", "mercado", "supermercado", "padaria", "refeição"],
    "Transporte": ["uber", "99", "metrô", "metro", "ônibus", "onibus", "postos", "combustível", "combustivel", "gasolina", "trem", "trânsito"],
    "Moradia": ["aluguel", "condomínio", "iptu", "luz", "energia", "água", "agua", "internet", "telefone"],
    "Saúde": ["farmácia", "farmacia", "hospital", "clínica", "clinica", "unimed", "dental", "médico", "medico", "saúde", "saude"],
    "Educação": ["escola", "faculdade", "cursos", "curso", "universidade", "material"],
    "Lazer": ["cinema", "spotify", "netflix", "hbo", "viagem", "viagens", "restaurante"],
    "Compras": ["loja", "shopping", "amazon", "mercado", "roupa", "present", "eletrônico", "eletronico"],
    "Serviços": ["manutenção", "manutencao", "limpeza", "seguro", "serviço", "servico"],
    "Assinaturas": ["assinatura", "netflix", "spotify", "apple", "google", "prime", "club"],
}

DEFAULT_CATEGORY = "Outros"


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    renamed = {}
    for col in df.columns:
        col_key = str(col).strip()
        if col_key in COLUMN_MAP:
            renamed[col] = COLUMN_MAP[col_key]
        else:
            lower_col = col_key.lower()
            if lower_col in {"data", "date"}:
                renamed[col] = "date"
            elif lower_col in {"descrição", "descricao", "description"}:
                renamed[col] = "description"
            elif lower_col in {"valor", "amount", "valor bruto", "valor líquido", "valor liquido"}:
                renamed[col] = "amount"
            elif lower_col in {"categoria", "category", "label"}:
                renamed[col] = "category"
    return df.rename(columns=renamed)


def safe_parse_date(value):
    try:
        return pd.to_datetime(value, dayfirst=True, errors="coerce")
    except Exception:
        return pd.NaT


def safe_parse_amount(value):
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text:
        return np.nan
    text = text.replace("R$", "").replace("$", "").strip()
    if text.count(",") > 0 and text.count(".") > 0:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    else:
        text = text.replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return np.nan


def transaction_hash(row: pd.Series) -> str:
    raw = f"{row.get('date')}_{row.get('description', '')}_{row.get('amount')}_{row.get('category', '')}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def categorize_description(description: str) -> str:
    if not isinstance(description, str) or not description.strip():
        return DEFAULT_CATEGORY
    text = description.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                return category
    return DEFAULT_CATEGORY