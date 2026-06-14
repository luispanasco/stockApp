"""Catalog queries against the PRODUCTS database (nasys.Product)."""
from ..config import settings
from ..db import products_conn


def image_url(product_code: str) -> str:
    code = (product_code or "").strip()
    return f"{settings.s3_link}/{code}{settings.s3_image_ext}"


def _row_to_product(row: dict) -> dict:
    code = (row.get("ProductCode") or "").strip()
    return {
        "code": code,
        "name": (row.get("ProductName") or "").strip(),
        "description": (row.get("ProductDescription") or "").strip(),
        "listPrice": float(row.get("ProductPrice") or 0),
        "isPublic": bool(row.get("ProductIsPublic")),
        "brandId": row.get("BrandId"),
        "categoryId": row.get("CategoryId"),
        "imageUrl": image_url(code),
    }


def search_products(q: str, limit: int = 50) -> list[dict]:
    like = f"%{q}%"
    with products_conn() as conn:
        cur = conn.cursor(as_dict=True)
        cur.execute(
            """
            SELECT TOP (%s)
                   ProductCode, ProductName, ProductDescription, ProductPrice,
                   ProductIsPublic, BrandId, CategoryId
            FROM nasys.Product
            WHERE ProductCode LIKE %s
               OR ProductName LIKE %s
               OR ProductDescription LIKE %s
            ORDER BY ProductName
            """,
            (limit, like, like, like),
        )
        return [_row_to_product(r) for r in cur.fetchall()]


def get_product(code: str) -> dict | None:
    with products_conn() as conn:
        cur = conn.cursor(as_dict=True)
        cur.execute(
            """
            SELECT ProductCode, ProductName, ProductDescription, ProductPrice,
                   ProductIsPublic, BrandId, CategoryId
            FROM nasys.Product
            WHERE ProductCode = %s
            """,
            (code,),
        )
        row = cur.fetchone()
        return _row_to_product(row) if row else None
