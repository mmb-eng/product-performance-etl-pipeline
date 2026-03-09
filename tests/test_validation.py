import pandas as pd
from utils.validation import validate_products


def test_validate_product_dataframe():
    """
    Test that invalid products are removed during validation.
    """

    test_data = pd.DataFrame(
        [
            {
                "title": "Valid Product",
                "product_url": "https://example.com/product",
                "price": 99.99,
                "rate": 4.5,
                "position": 1,
            },
            {
                "title": None,
                "product_url": "https://example.com/invalid",
                "price": 0,
                "rate": 6,
                "position": -1,
            },
        ]
    )

    df_valid = validate_products(test_data)

    assert df_valid.shape[0] == 1
    assert df_valid.iloc[0]["title"] == "Valid Product"
