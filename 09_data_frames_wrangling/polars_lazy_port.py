import polars as pl

def clean_and_impute_transactions_pl(lf: pl.LazyFrame) -> pl.LazyFrame:
    """Function to sanitize the input data.

    Args:
        lf (pl.LazyFrame): Input to the function a Polar LazyFrame

    Returns:
        pl.LazyFrame: Sanitized Polar LazyFrame
    """
    lf = lf.with_columns([pl.col('category').str.strip_chars().str.to_lowercase().alias('category')])
    lf = lf.with_columns([pl.col('amount_raw').cast(pl.String, strict=False).str.strip_chars().str.replace_all(r"^\((.*)\)$", r"-$1").str.replace_all(r"[$,]", "").cast(pl.Float64, strict=False).alias('amount_clean')])
    lf = lf.with_columns([pl.col('amount_clean').is_null().alias('was_imputed'),pl.coalesce([
        pl.col('amount_clean'),
        pl.col('amount_clean').median().over('category'),
        pl.col('amount_clean').median(),
        pl.lit(0.0),
    ]).alias('imputed_amount')])
    return lf

def deduplicate_latest_state_pl(lf: pl.LazyFrame,
                                key_col: str = "user_id",
                                ts_col: str = "updated_at",
                                tie_breaker_col: str = "version",
) -> pl.LazyFrame:
    """Function to find the latest state of a record in a Polar LazyFrame

    Args:
        lf (pl.LazyFrame): The lazy frame supplied as input to the function
        key_col (str, optional): The column which uniquely identifies a record
        ts_col (str, optional): The timestamp at which record was updated
        tie_breaker_col (str, optional): Used when there's a tie in results.

    Returns:
        pl.LazyFrame: LazyFrame having the latest state of the record.
    """

    lf = lf.with_columns([pl.col(key_col).cast(pl.String, strict=False).str.strip_chars().str.to_lowercase().alias(key_col)])
    lf = lf.with_columns([pl.col(ts_col).str.to_datetime(time_zone='UTC', strict=False, format='%+').alias(ts_col)])
    lf = lf.filter(pl.col(key_col).is_not_null() & (pl.col(key_col)!="") & (pl.col(ts_col).is_not_null()))
    lf = lf.sort([key_col, ts_col, tie_breaker_col], nulls_last=False).group_by(key_col).agg(pl.all().last()).sort(key_col)
    return lf