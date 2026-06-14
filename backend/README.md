# StockApp Backend (FastAPI)

Backend-for-frontend that the mobile app talks to. It holds all credentials and
fans out to: the **Products** SQL Server (catalog/search), the **Hub** SQL Server
(login), the **SOAP** stock service (live per-warehouse stock), and **S3** (photos).

## Setup

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
# Copy .env.example to .env and fill in credentials (already done locally).
```

## Run (development)

```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Interactive API docs: http://localhost:8000/docs

## Endpoints

| Method | Path                       | Auth | Description                                  |
|--------|----------------------------|------|----------------------------------------------|
| GET    | `/health`                  | no   | Liveness check                               |
| POST   | `/auth/login`              | no   | `{username, password}` → JWT + user          |
| GET    | `/auth/me`                 | yes  | Decoded token payload                        |
| GET    | `/products/search?q=`      | yes  | Search catalog by code/name/description      |
| GET    | `/products/{code}`         | yes  | Product detail (catalog list price + photo)  |
| GET    | `/products/{code}/stock`   | yes  | Live stock per warehouse via SOAP            |

- Auth uses the existing Hub `dbo.hub_funcionarios` bcrypt hashes; login key is `username`.
- `precioCosto` is stripped for users whose RBAC `role` is not in `COST_PRICE_ROLES` (default `admin`).
- `servidor` defaults to `STOCK_DEFAULT_SERVER` (`lindo4`); override via `?servidor=`.

## Notes / open items
- S3 image URL pattern: `{S3_LINK}/{ProductCode}.jpg` (`.jpg` configurable via `S3_IMAGE_EXT`).
  Confirm the real extension/case against a product that has a photo.
- List price comes from catalog `ProductPrice`; SOAP `precioLista` can be 0.
- For production, load secrets from AWS Secrets Manager / env vars instead of `.env`,
  and restrict CORS in `app/main.py` to the app's origin.
```
