import pandas as pd

def deduplicate_latest_state(
        dataframe: pd.DataFrame,
        key_col: str = "user_id",
        ts_col: str = "updated_at",
        tie_breaker_col: str = "version",
) -> pd.DataFrame:

    df = dataframe.copy()
    df[key_col] = df[key_col].astype('string').str.lower().str.strip()
    df = df.dropna(subset=[key_col])
    df = df[df[key_col]!=""]
    df[ts_col] = pd.to_datetime(df[ts_col], utc=True, errors="coerce", format='ISO8601')
    df = df.dropna(subset=[ts_col])
    sorted_df = df.sort_values(
        by=[key_col, ts_col, tie_breaker_col], ascending=[True, True, True], na_position='first'
    )
    sorted_df = sorted_df.drop_duplicates(subset=[key_col], keep='last').reset_index(drop=True)

    return sorted_df


raw_profile_changelog = [
    {"user_id": "u_01", "email": "alice_new@example.com", "tier": "Pro", "updated_at": "2026-12-01T12:30:00Z", "version": 2},
    {"user_id": "u_01", "email": "alice_old@example.com", "tier": "Free", "updated_at": "2026-12-01T10:00:00Z", "version": 1},  # out-of-order arrival
    {"user_id": "u_02", "email": "bob_v2@example.com", "tier": "Enterprise", "updated_at": "2026-12-01T11:00:00Z", "version": 2},
    {"user_id": "u_02", "email": "bob_v1@example.com", "tier": "Pro", "updated_at": "2026-12-01T15:30:00+05:30", "version": 1},  # 10:00:00Z -> older!
    {"user_id": "u_03", "email": "charlie_v1@example.com", "tier": "Free", "updated_at": "2026-12-01T09:00:00Z", "version": 1},
    {"user_id": "u_03", "email": "charlie_v2@example.com", "tier": "Pro", "updated_at": "2026-12-01T09:00:00Z", "version": 2},   # exact ts tie
    {"user_id": "u_04", "email": "dana_valid@example.com", "tier": "Free", "updated_at": "2026-12-01T08:00:00Z", "version": 1},
    {"user_id": "u_04", "email": "dana_corrupt@example.com", "tier": "Pro", "updated_at": None, "version": 2},                    # missing timestamp
    {"user_id": None, "email": "ghost@example.com", "tier": "Free", "updated_at": "2026-12-01T14:00:00Z", "version": 1},         # missing user_id
]