import shelve
import pandas as pd
from airflow.providers.postgres.hooks.postgres import PostgresHook
from utils.validation import validate_products


def load_data_to_staging(temp_db_path: str):
    """
    Load scraped product data from Shelve storage into the PostgreSQL staging table.
    """
    hook = PostgresHook(postgres_conn_id="PostgreSQL")

    with shelve.open(temp_db_path) as db:
        exported_products = db.get("scrapped_products_list", [])

        if not exported_products:
            return

        rows = [
            (
                product["product_id"],
                product["search_website"],
                product["sponsored"],
                product["title"],
                product["price"],
                product["rate"],
                product["bought_last_month"],
                product["product_url"],
                product["position"],
            )
            for product in exported_products
        ]

        if rows:
            hook.insert_rows(
                table="staging.exported_data",
                rows=rows,
                target_fields=[
                    "product_id",
                    "search_website",
                    "sponsored",
                    "title",
                    "price",
                    "rate",
                    "bought_last_month",
                    "product_url",
                    "position",
                ],
            )


def transform_data(temp_db_path: str):
    """
    Extract data from staging table, clean it, and store the transformed dataset in Shelve.
    """
    hook = PostgresHook(postgres_conn_id="PostgreSQL")
    query = "SELECT * FROM staging.exported_data"
    conn = hook.get_conn()
    cursor = conn.cursor()
    cursor.execute(query)
    records = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    df = pd.DataFrame(records, columns=columns)

    df = df.astype(
        {
            "id": int,
            "product_id": int,
            "search_website": str,
            "sponsored": str,
            "title": str,
            "price": int,
            "rate": str,
            "bought_last_month": str,
            "product_url": str,
            "position": int,
            "export_date": "datetime64[ns]",
        }
    )

    try:
        # Clean and convert fields
        df["bought_last_month"] = (
            df["bought_last_month"]
            .apply(lambda x: x[: x.find(" ")])
            .str.findall(r"\d+")
            .apply(lambda x: int(x[0]) if x else None)
        )
        df["rate"] = df["rate"].apply(lambda x: x[: x.find(" ")]).astype(float)

        # Select and rename relevant columns
        df = df[
            [
                "product_id",
                "search_website",
                "sponsored",
                "title",
                "product_url",
                "price",
                "rate",
                "position",
                "bought_last_month",
                "export_date",
            ]
        ]
        df["date"] = df["export_date"].dt.date
        df.rename(columns={"bought_last_month": "bought_last_month_over"}, inplace=True)

        # Validate data
        df = validate_products(df)

        with shelve.open(temp_db_path) as db:
            db["transformed_data"] = df
            db.sync()

    except Exception as error:
        raise RuntimeError(f"Data transformation failed: {error}")


def validate_transformed_data(temp_db_path: str):
    """
    Automated data quality checks on transformed data before loading to the core warehouse.
    """
    with shelve.open(temp_db_path) as db:
        if "transformed_data" not in db:
            raise ValueError("Transformed data not found for validation.")
        df = db["transformed_data"]

    errors = []

    # Data quality checks
    if df.empty:
        errors.append("Transformed data is empty.")
    if df["product_id"].isnull().any():
        errors.append("Null values in product_id.")
    if (df["price"] <= 0).any():
        errors.append("Price contains non-positive values.")
    if not df["rate"].between(0, 5).all():
        errors.append("Rating values out of 0-5 range.")
    if (df["position"] <= 0).any():
        errors.append("Invalid product position values.")

    if errors:
        raise ValueError(f"Data quality checks failed:\n{errors}")

    print("Data quality validation passed.")


def store_transformed_data(temp_db_path: str):
    """
    Load validated and transformed data from Shelve into the PostgreSQL core products table.
    """
    with shelve.open(temp_db_path) as db:
        if "transformed_data" not in db:
            raise ValueError("Transformed data not found in temporary storage.")
        data = db["transformed_data"]

    hook = PostgresHook(postgres_conn_id="PostgreSQL")
    records = [tuple(row) for row in data.itertuples(index=False, name=None)]
    columns = data.columns.tolist()

    hook.insert_rows(
        table="core.products",
        rows=records,
        target_fields=columns,
    )