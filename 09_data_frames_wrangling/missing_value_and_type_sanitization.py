import numpy as np
import pandas as pd

raw_data = [
    {"txn_id": "t_01", "category": "SaaS", "amount_raw": "$1,200.50"},
    {"txn_id": "t_02", "category": " saas ", "amount_raw": "  $800.00 "},
    {"txn_id": "t_03", "category": "SaaS", "amount_raw": "N/A"},
    {"txn_id": "t_04", "category": "SaaS", "amount_raw": "$1,600.00"},
    {"txn_id": "t_05", "category": "Hardware", "amount_raw": "$3,500.00"},
    {"txn_id": "t_06", "category": "Hardware", "amount_raw": None},
    {"txn_id": "t_07", "category": "Hardware", "amount_raw": "-$250.75"},
    {"txn_id": "t_08", "category": "Hardware", "amount_raw": "($150.00)"},
    {"txn_id": "t_09", "category": "Cloud", "amount_raw": "$420.00"},
    {"txn_id": "t_10", "category": "Cloud", "amount_raw": "-"},
    {"txn_id": "t_11", "category": "Enterprise", "amount_raw": "N/A"},
    {"txn_id": "t_12", "category": "Enterprise", "amount_raw": np.nan},
]

def clean_and_impute_transactions(dataframe: pd.DataFrame) -> pd.DataFrame:
    df = dataframe.copy()
    df['category'] = df['category'].str.lower().str.strip()
    cleaned_str = df['amount_raw'].astype('string').str.strip().str.replace(r"^\((.*)\)$", r"-\1", regex=True)
    cleaned_str = cleaned_str.str.replace(r"[$,]", "", regex=True)
    df['amount_clean'] = pd.to_numeric(cleaned_str, errors="coerce").astype('float64')
    df['was_imputed'] = df['amount_clean'].isna()
    
    group_medians = df.groupby('category')['amount_clean'].transform('median')
    global_median = df['amount_clean'].median()
    df['imputed_amount'] = (
        df['amount_clean']
        .fillna(group_medians)
        .fillna(global_median if pd.notna(global_median) else 0.0)
        .astype('float64')
    )
    return df