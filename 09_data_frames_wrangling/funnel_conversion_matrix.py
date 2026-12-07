import numpy as np
import pandas as pd

def build_funnel_matrix(
        dataframe: pd.DataFrame,
        stages: tuple[str, ...] = ('view', 'cart', 'checkout', 'purchase')
) -> pd.DataFrame:
    """Function to build funnel matrix

    Args:
        dataframe (pd.DataFrame): Input Data Frame
        stages (tuple[str, ...], optional): Different stages present in the input dataframe, defaults to ('view', 'cart', 'checkout', 'purchase').

    Raises:
        ValueError: if the number of normalized stages is less than 2
        ValueError: if there are duplicate stages

    Returns:
        pd.DataFrame: Funnel Matrix stage to stage dropoff percentage
    """

    df = dataframe.copy()
    normalized_stages = tuple(s.lower().strip() for s in stages)
    if len(normalized_stages)<2:
        raise ValueError("Stages are not valid!")
    if len(set(normalized_stages))!=len(normalized_stages):
        raise ValueError("Stages must be unique")
    df['channel'] = df['channel'].str.lower().str.strip()
    df['event'] = df['event'].str.lower().str.strip()
    df = df[df['event'].isin(normalized_stages)]
    funnel_matrix = df.pivot_table(
        index='channel',
        columns='event',
        values='user_id',
        aggfunc="nunique",
        fill_value=0
    ).reindex(columns=list(normalized_stages), fill_value=0)
    for (prev_stage, curr_stage) in zip(normalized_stages[:-1], normalized_stages[1:]):
        funnel_matrix[f"{prev_stage}_to_{curr_stage}_dropoff_pct"] = np.round(np.where(funnel_matrix[prev_stage]>0, ((funnel_matrix[prev_stage]-funnel_matrix[curr_stage])/(funnel_matrix[prev_stage]))*100, 0.0), 2)
    funnel_matrix['overall_pct'] = np.round(np.where(funnel_matrix[normalized_stages[0]]>0, (funnel_matrix[normalized_stages[-1]]/funnel_matrix[normalized_stages[0]])*100, 0.0), 2)
    return funnel_matrix
    


raw_funnel_events = [
    # Organic channel: 4 views -> 3 carts -> 2 checkouts -> 1 purchase
    {"user_id": "u_01", "channel": "Organic", "event": "view", "ts": "2026-12-01T10:00:00Z"},
    {"user_id": "u_01", "channel": "Organic", "event": "view", "ts": "2026-12-01T10:01:00Z"},  # duplicate view
    {"user_id": "u_01", "channel": "Organic", "event": "cart", "ts": "2026-12-01T10:05:00Z"},
    {"user_id": "u_01", "channel": "Organic", "event": "checkout", "ts": "2026-12-01T10:10:00Z"},
    {"user_id": "u_01", "channel": "Organic", "event": "purchase", "ts": "2026-12-01T10:12:00Z"},
    {"user_id": "u_02", "channel": "Organic", "event": "view", "ts": "2026-12-01T11:00:00Z"},
    {"user_id": "u_02", "channel": "Organic", "event": "cart", "ts": "2026-12-01T11:03:00Z"},
    {"user_id": "u_02", "channel": "Organic", "event": "checkout", "ts": "2026-12-01T11:08:00Z"},
    {"user_id": "u_03", "channel": "Organic", "event": "view", "ts": "2026-12-01T12:00:00Z"},
    {"user_id": "u_03", "channel": "Organic", "event": "cart", "ts": "2026-12-01T12:04:00Z"},
    {"user_id": "u_04", "channel": "Organic", "event": "view", "ts": "2026-12-01T13:00:00Z"},
    # Paid Search channel: 3 views -> 2 carts -> 2 checkouts -> 2 purchases
    {"user_id": "u_05", "channel": "Paid Search", "event": "view", "ts": "2026-12-01T09:00:00Z"},
    {"user_id": "u_05", "channel": "Paid Search", "event": "cart", "ts": "2026-12-01T09:02:00Z"},
    {"user_id": "u_05", "channel": "Paid Search", "event": "cart", "ts": "2026-12-01T09:03:00Z"},  # duplicate cart
    {"user_id": "u_05", "channel": "Paid Search", "event": "checkout", "ts": "2026-12-01T09:06:00Z"},
    {"user_id": "u_05", "channel": "Paid Search", "event": "purchase", "ts": "2026-12-01T09:09:00Z"},
    {"user_id": "u_06", "channel": "Paid Search", "event": "view", "ts": "2026-12-01T09:30:00Z"},
    {"user_id": "u_06", "channel": "Paid Search", "event": "cart", "ts": "2026-12-01T09:35:00Z"},
    {"user_id": "u_06", "channel": "Paid Search", "event": "checkout", "ts": "2026-12-01T09:40:00Z"},
    {"user_id": "u_06", "channel": "Paid Search", "event": "purchase", "ts": "2026-12-01T09:45:00Z"},
    {"user_id": "u_07", "channel": "Paid Search", "event": "view", "ts": "2026-12-01T10:00:00Z"},
    # Referral channel: 2 views -> 1 cart -> 0 checkouts -> 0 purchases (zero-division trap)
    {"user_id": "u_08", "channel": "Referral", "event": "view", "ts": "2026-12-01T14:00:00Z"},
    {"user_id": "u_08", "channel": "Referral", "event": "cart", "ts": "2026-12-01T14:05:00Z"},
    {"user_id": "u_09", "channel": "Referral", "event": "view", "ts": "2026-12-01T15:00:00Z"},
]