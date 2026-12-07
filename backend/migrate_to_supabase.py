
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import (
    create_engine,
    MetaData,
    select,
    text,
    inspect,
)


# 1. LOAD ENVIRONMENT VARIABLES
PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

LOCAL_DATABASE_URL = os.getenv("LOCAL_DATABASE_URL")
SUPABASE_DATABASE_URL = os.getenv("DATABASE_URL")

if not LOCAL_DATABASE_URL or not SUPABASE_DATABASE_URL:
    raise ValueError("Database URLs missing in .env file")


# 2. DATABASE CONNECTIONS
local_engine = create_engine(LOCAL_DATABASE_URL)
supabase_engine = create_engine(SUPABASE_DATABASE_URL)


# 3. TABLE MIGRATION ORDER
TABLE_ORDER = [
    "users",
    "categories",
    "products",
    "product_variants",
    "carts",
    "orders",
    "cart_items",
    "order_items",
    "order_tracking",
    "payments",
    "password_reset_tokens",
]


# 4. GET TABLE COUNTS
def get_table_counts(engine):
    metadata = MetaData()
    metadata.reflect(bind=engine, schema="public")

    counts = {}

    with engine.connect() as conn:
        for table_name in TABLE_ORDER:

            table = metadata.tables.get(
                f"public.{table_name}"
            )

            if table is None:
                raise ValueError(
                    f"Table '{table_name}' not found"
                )

            counts[table_name] = conn.execute(
                select(text("COUNT(*)")).select_from(table)
            ).scalar_one()

    return counts


# 5. RESET AUTO-INCREMENT SEQUENCES
def reset_sequences(target_conn, inspector):

    for table_name in TABLE_ORDER:

        primary_keys = inspector.get_pk_constraint(
            table_name,
            schema="public"
        ).get("constrained_columns", [])

        for column_name in primary_keys:

            sequence = target_conn.execute(
                text("""
                    SELECT pg_get_serial_sequence(
                        :table_name,
                        :column_name
                    )
                """),
                {
                    "table_name": f"public.{table_name}",
                    "column_name": column_name,
                }
            ).scalar_one_or_none()

            if sequence:

                query = text(f"""
                    SELECT setval(
                        CAST(:sequence_name AS regclass),
                        COALESCE(
                            (
                                SELECT MAX("{column_name}")
                                FROM public."{table_name}"
                            ),
                            1
                        ),
                        (
                            SELECT COUNT(*) > 0
                            FROM public."{table_name}"
                        )
                    )
                """)

                target_conn.execute(
                    query,
                    {"sequence_name": sequence}
                )

                print(
                    f"Sequence reset: {table_name}.{column_name}"
                )


# 6. MIGRATE DATA
def migrate_data():

    source_metadata = MetaData()
    target_metadata = MetaData()

    source_metadata.reflect(
        bind=local_engine,
        schema="public"
    )

    target_metadata.reflect(
        bind=supabase_engine,
        schema="public"
    )

    source_tables = {}
    target_tables = {}

    # Verify all tables exist
    for name in TABLE_ORDER:

        source_table = source_metadata.tables.get(
            f"public.{name}"
        )

        target_table = target_metadata.tables.get(
            f"public.{name}"
        )

        if source_table is None:
            raise ValueError(
                f"Local table missing: {name}"
            )

        if target_table is None:
            raise ValueError(
                f"Supabase table missing: {name}"
            )

        source_tables[name] = source_table
        target_tables[name] = target_table

    # Check Supabase is empty
    print("\nChecking Supabase tables...")

    target_counts = get_table_counts(supabase_engine)

    if any(count > 0 for count in target_counts.values()):
        raise RuntimeError(
            "Supabase tables are not empty. Migration cancelled."
        )

    print("Supabase tables are empty.")

    # Display local records
    source_counts = get_table_counts(local_engine)

    print("\nLOCAL DATABASE RECORDS:")

    for name, count in source_counts.items():
        print(f"{name}: {count}")

    print("\nStarting migration...")

    # All inserts happen in one transaction.
    # Any error rolls back all inserted records.
    with supabase_engine.begin() as target_conn:

        with local_engine.connect() as source_conn:

            for name in TABLE_ORDER:

                source_table = source_tables[name]
                target_table = target_tables[name]

                rows = source_conn.execute(
                    select(source_table)
                ).mappings().all()

                if not rows:
                    print(f"{name}: 0 records - skipped")
                    continue

                data = [
                    dict(row)
                    for row in rows
                ]

                target_conn.execute(
                    target_table.insert(),
                    data
                )

                print(
                    f"{name}: {len(data)} records copied"
                )

            # Reset sequences after explicit ID insertion
            inspector = inspect(supabase_engine)

            reset_sequences(
                target_conn,
                inspector
            )

    print("\nData migration completed successfully!")


# 7. VERIFY MIGRATION
def verify_migration():

    local_counts = get_table_counts(local_engine)
    supabase_counts = get_table_counts(supabase_engine)

    print("\nMIGRATION VERIFICATION")
    print("-" * 55)

    all_match = True

    for name in TABLE_ORDER:

        local_count = local_counts[name]
        supabase_count = supabase_counts[name]

        status = (
            "MATCH"
            if local_count == supabase_count
            else "MISMATCH"
        )

        if status == "MISMATCH":
            all_match = False

        print(
            f"{name}: Local={local_count}, "
            f"Supabase={supabase_count} [{status}]"
        )

    print("-" * 55)

    if all_match:
        print("SUCCESS: All table counts match.")
    else:
        print("WARNING: Some table counts do not match.")


# 8. MAIN
if __name__ == "__main__":

    try:

        print("Local database:", local_engine.url.database)
        print("Supabase database:", supabase_engine.url.database)

        confirmation = input(
            "\nType MIGRATE to start copying data: "
        )

        if confirmation == "MIGRATE":

            migrate_data()
            verify_migration()

        else:
            print("Migration cancelled.")

    finally:

        local_engine.dispose()
        supabase_engine.dispose()
