"""SQL Server connection helpers for the two databases."""
from contextlib import contextmanager
import pymssql

from .config import settings


@contextmanager
def products_conn():
    """Connection to the PRODUCTS database (na_he)."""
    conn = pymssql.connect(
        server=settings.products_db_host,
        port=settings.products_db_port,
        user=settings.products_db_user,
        password=settings.products_db_password,
        database=settings.products_db_name,
        login_timeout=8,
        timeout=30,
    )
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def login_conn():
    """Connection to the LOGIN / Hub database (nami_business)."""
    conn = pymssql.connect(
        server=settings.login_db_host,
        port=settings.login_db_port,
        user=settings.login_db_user,
        password=settings.login_db_password,
        database=settings.login_db_name,
        login_timeout=8,
        timeout=30,
    )
    try:
        yield conn
    finally:
        conn.close()
