import pandas as pd
from utils.logging_config import setup_logger

logger = setup_logger(__name__)


def validate_products(df: pd.DataFrame) -> pd.DataFrame:
    """
    Validate product dataset and remove invalid records.
    """

    logger.info("Starting product validation")

    df_valid = df.dropna(subset=["title", "product_url"])

    df_valid = df_valid[
        df_valid["price"].apply(lambda x: isinstance(x, (int, float)) and x > 0)
    ]

    df_valid = df_valid[
        df_valid["rate"].apply(lambda x: isinstance(x, (int, float)) and 0 <= x <= 5)
    ]

    df_valid = df_valid[
        df_valid["position"].apply(lambda x: isinstance(x, int) and x >= 1)
    ]

    logger.info("Product validation completed successfully")

    return df_valid
