import pandas as pd

def flag_revenue_anomalies(dataframe: pd.DataFrame, window: str = '7D', min_periods: int = 3, z_threshold: float = 2.0) -> pd.DataFrame:
    df = dataframe.copy()
    df['date'] = pd.to_datetime(df['date'])
    df_sorted = df.sort_values(
        by=['city', 'date'],
        ascending=[True, True]
        
    ).reset_index(drop=True)
    window_7d = df_sorted.groupby('city').rolling(window, on='date', min_periods=min_periods, closed='left')['revenue']
    rolling_7d_mean = window_7d.mean().reset_index(level=0, drop=True)
    rolling_7d_std = window_7d.std().reset_index(level=0, drop=True)
    df_sorted['rolling_mean'] = rolling_7d_mean
    df_sorted['rolling_std'] = rolling_7d_std
    threshold = rolling_7d_mean+z_threshold*rolling_7d_std
    df_sorted['is_anomaly'] = ((df_sorted['revenue']>threshold) & (rolling_7d_std>0)).fillna(False)
    return df_sorted



raw_revenue = [
    {"city": "Bengaluru", "date": "2026-11-03", "revenue": 12000.0},
    {"city": "Bengaluru", "date": "2026-11-01", "revenue": 11500.0},  # out of order
    {"city": "Bengaluru", "date": "2026-11-02", "revenue": 12200.0},
    {"city": "Bengaluru", "date": "2026-11-06", "revenue": 11800.0},  # 2-day calendar gap
    {"city": "Bengaluru", "date": "2026-11-07", "revenue": 12100.0},
    {"city": "Bengaluru", "date": "2026-11-08", "revenue": 48000.0},  # massive spike!
    {"city": "Bengaluru", "date": "2026-11-09", "revenue": 11900.0},
    {"city": "Coimbatore", "date": "2026-11-01", "revenue": 5000.0},
    {"city": "Coimbatore", "date": "2026-11-02", "revenue": 5100.0},
    {"city": "Coimbatore", "date": "2026-11-03", "revenue": 4950.0},
    {"city": "Coimbatore", "date": "2026-11-04", "revenue": 5050.0},
    {"city": "Coimbatore", "date": "2026-11-05", "revenue": 5200.0},
    {"city": "Coimbatore", "date": "2026-11-06", "revenue": 4900.0},
    {"city": "Coimbatore", "date": "2026-11-07", "revenue": 5150.0},
    {"city": "Coimbatore", "date": "2026-11-08", "revenue": 8900.0},   # moderate spike
]