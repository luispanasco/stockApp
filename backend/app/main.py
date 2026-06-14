"""StockApp backend — FastAPI entrypoint."""
import logging

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .auth import authenticate, create_access_token, current_user, can_see_cost
from .config import settings
from .services.catalog import search_products, get_product
from .services.stock_service import stock_service

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="StockApp API", version="0.1.0")

# Open CORS during development; tighten to the app's origin before production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------------------------------- #
# Models
# --------------------------------------------------------------------------- #
class LoginRequest(BaseModel):
    username: str
    password: str


# --------------------------------------------------------------------------- #
# Health
# --------------------------------------------------------------------------- #
@app.get("/health")
def health():
    return {"status": "ok"}


# --------------------------------------------------------------------------- #
# Auth
# --------------------------------------------------------------------------- #
@app.post("/auth/login")
def login(body: LoginRequest):
    user = authenticate(body.username, body.password)
    token = create_access_token(user)
    return {
        "accessToken": token,
        "tokenType": "bearer",
        "user": {
            "id": user["id"],
            "name": user.get("nombre"),
            "username": user.get("username"),
            "jobRole": user.get("cargo"),
            "role": (user.get("role") or "").lower(),
        },
    }


@app.get("/auth/me")
def me(user: dict = Depends(current_user)):
    return user


# --------------------------------------------------------------------------- #
# Catalog
# --------------------------------------------------------------------------- #
@app.get("/products/search")
def products_search(
    q: str = Query(..., min_length=1),
    limit: int = Query(50, ge=1, le=200),
    user: dict = Depends(current_user),
):
    return {"results": search_products(q, limit)}


@app.get("/products/{code}")
def product_detail(code: str, user: dict = Depends(current_user)):
    product = get_product(code)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.get("/products/{code}/stock")
def product_stock(
    code: str,
    servidor: str | None = Query(None),
    user: dict = Depends(current_user),
):
    servidor = servidor or settings.stock_default_server
    result = stock_service.buscar_stock(servidor, code)
    # Hide cost price from users whose RBAC role isn't authorized.
    if not can_see_cost(user):
        result.pop("precioCosto", None)
    return result
