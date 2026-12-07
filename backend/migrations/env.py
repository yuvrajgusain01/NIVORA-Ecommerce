
from logging.config import fileConfig
import os
import sys
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, pool
from dotenv import load_dotenv


# -----------------------------------
# Project paths
# -----------------------------------

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = Path(__file__).resolve().parents[2]

# Add backend directory to Python path
sys.path.insert(0, str(BACKEND_DIR))


# -----------------------------------
# Load environment variables
# -----------------------------------

load_dotenv(PROJECT_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL not found in ecommerce_02/.env"
    )


# -----------------------------------
# Import SQLAlchemy models
# -----------------------------------

from database.databaseModel import Base


# -----------------------------------
# Alembic configuration
# -----------------------------------

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Connect Alembic with SQLAlchemy models
target_metadata = Base.metadata

# Set database URL dynamically
config.set_main_option(
    "sqlalchemy.url",
    DATABASE_URL.replace("%", "%%")
)


# -----------------------------------
# Offline migrations
# -----------------------------------

def run_migrations_offline() -> None:

    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


# -----------------------------------
# Online migrations
# -----------------------------------

def run_migrations_online() -> None:

    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


# -----------------------------------
# Run migrations
# -----------------------------------

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
