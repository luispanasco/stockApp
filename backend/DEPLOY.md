# Deploying the backend to AWS App Runner

App Runner builds from this GitHub repo (no Docker needed), gives you an HTTPS
URL, keeps the service running, and redeploys automatically on every push to
`main`. Config lives in [apprunner.yaml](apprunner.yaml).

## One-time setup (AWS Console)

1. **Make sure the latest code is on GitHub** (includes `backend/apprunner.yaml`).

2. AWS Console → search **App Runner** → **Create service**.

3. **Source**
   - Repository type: **Source code repository**
   - Click **Add new** → connect **GitHub** (installs the "AWS Connector for
     GitHub"; authorize it for the `luispanasco/stockApp` repo).
   - Repository: `luispanasco/stockApp`  ·  Branch: `main`
   - **Source directory:** `backend`   ← important
   - Deployment trigger: **Automatic** (redeploy on every push)

4. **Build settings**
   - Choose **Use a configuration file** (it reads `backend/apprunner.yaml`).

5. **Service settings**
   - Service name: `stockapp-api`
   - vCPU / Memory: **0.25 vCPU / 0.5 GB** is plenty to start (cheapest).
   - Port: **8000** (matches apprunner.yaml).
   - **Environment variables** — add each row below (Source = "Plain text" for
     now; see hardening note to move secrets to Secrets Manager later):

     | Name | Value |
     |------|-------|
     | `PRODUCTS_DB_HOST` | `34.197.48.118` |
     | `PRODUCTS_DB_PORT` | `1433` |
     | `PRODUCTS_DB_NAME` | `na_he` |
     | `PRODUCTS_DB_USER` | `nasys` |
     | `PRODUCTS_DB_PASSWORD` | `#sqlAmor0808!` |
     | `LOGIN_DB_HOST` | `179.27.97.70` |
     | `LOGIN_DB_PORT` | `1433` |
     | `LOGIN_DB_NAME` | `nami_business` |
     | `LOGIN_DB_USER` | `nasys` |
     | `LOGIN_DB_PASSWORD` | `#sqlAmor0808!` |
     | `S3_LINK` | `https://nami-uy.s3.sa-east-1.amazonaws.com/products` |
     | `S3_IMAGE_EXT` | `.jpg` |
     | `STOCK_SERVICE_URL` | `https://api-stk.nami.com.uy/ServicioStk.asmx` |
     | `STOCK_DEFAULT_SERVER` | `lindo4` |
     | `JWT_SECRET` | *(your long random secret)* |
     | `JWT_ALGORITHM` | `HS256` |
     | `JWT_EXPIRE_MINUTES` | `720` |
     | `COST_PRICE_ROLES` | `admin` |

     (In the console the value is stored literally — no quotes needed, so the
     `#` in the password is fine here, unlike in a .env file.)

6. **Health check** (under additional settings)
   - Protocol: **HTTP**, Path: **/health**

7. **Create & deploy.** First build takes ~5–10 min. When done you get a URL like
   `https://xxxxx.us-east-1.awsapprunner.com`.

## Verify it works

- Open `https://<your-url>/health` → should show `{"status":"ok"}`.
- Open `https://<your-url>/docs` → try `POST /auth/login` with a real Hub user.

## Point the app at it

In `mobile/`, create a file named `.env` with:

```
EXPO_PUBLIC_API_URL=https://<your-url>
```

Restart `npx expo start`. The app now talks to AWS instead of your laptop, from
any network. (Leave the file out / blank to fall back to the local dev backend.)

## Things to confirm / harden

- **DB firewalls:** App Runner's outbound IP is dynamic. This works only if the
  SQL servers accept connections from any IP (they did from your laptop, so
  likely yes). If a DB is later locked to specific IPs, we add a VPC connector +
  NAT Gateway with an Elastic IP (extra setup/cost) to give a fixed egress IP.
- **Secrets:** move `*_DB_PASSWORD` and `JWT_SECRET` into **AWS Secrets Manager**
  and reference them via App Runner "secrets" instead of plain env vars.
- **CORS:** currently open (`*`) in `app/main.py`. Fine for an internal app;
  tighten if needed.
- **Rotate** the `nasys` SQL password at some point (it was shared in plaintext).
