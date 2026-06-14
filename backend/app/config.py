"""Application settings, loaded from the .env file via pydantic-settings."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- S3 (product photos) ---
    s3_link: str = ""
    s3_bucket_name: str = ""
    s3_region: str = ""
    s3_access_key_id: str = ""
    s3_secret_access_key: str = ""
    # Photos have no DB column; URL = {s3_link}/{ProductCode}{s3_image_ext}
    s3_image_ext: str = ".jpg"

    # --- Products DB (catalog / search) ---
    products_db_host: str
    products_db_port: int = 1433
    products_db_name: str
    products_db_user: str
    products_db_password: str

    # --- Login / Hub DB (employees & accounts) ---
    login_db_host: str
    login_db_port: int = 1433
    login_db_name: str
    login_db_user: str
    login_db_password: str

    # --- SOAP stock service ---
    stock_service_url: str = "https://api-stk.nami.com.uy/ServicioStk.asmx"
    stock_timeout: int = 30000          # ms
    stock_max_retries: int = 3
    stock_retry_delay: int = 3000       # ms
    stock_default_server: str = "lindo4"

    # --- Auth / JWT ---
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 720

    # RBAC roles allowed to see cost price (PrecioCosto). Comma-separated in env.
    cost_price_roles: str = "admin"

    @property
    def cost_price_role_set(self) -> set[str]:
        return {r.strip().lower() for r in self.cost_price_roles.split(",") if r.strip()}


settings = Settings()
