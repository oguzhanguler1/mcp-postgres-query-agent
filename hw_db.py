"""Shared PostgreSQL connection setup."""

import os

from dotenv import load_dotenv
from sqlalchemy import Engine, create_engine

load_dotenv()


def get_engine() -> Engine:
    """Create a SQLAlchemy engine from the PG_DSN environment variable."""
    dsn = os.getenv("PG_DSN")
    if not dsn:
        raise RuntimeError("PG_DSN is not set. Copy .env.example to .env and configure it.")
    return create_engine(dsn)
