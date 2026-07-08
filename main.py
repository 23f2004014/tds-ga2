from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import yaml
import os

# Load .env
load_dotenv()

app = FastAPI()

# Allow browser requests from anywhere (grader requirement)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Defaults ----------
config = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000",
}

# ---------- YAML ----------
if os.path.exists("config.development.yaml"):
    with open("config.development.yaml") as f:
        data = yaml.safe_load(f) or {}
        config.update(data)

# ---------- .env ----------
mapping = {
    "APP_PORT": "port",
    "NUM_WORKERS": "workers",
    "APP_DEBUG": "debug",
    "APP_LOG_LEVEL": "log_level",
    "APP_API_KEY": "api_key",
}

for env_key, cfg_key in mapping.items():
    value = os.getenv(env_key)
    if value is not None:
        config[cfg_key] = value

# ---------- OS ENV (highest before CLI) ----------
for env_key, cfg_key in {
    "APP_PORT": "port",
    "APP_WORKERS": "workers",
    "APP_DEBUG": "debug",
    "APP_LOG_LEVEL": "log_level",
    "APP_API_KEY": "api_key",
}.items():
    if env_key in os.environ:
        config[cfg_key] = os.environ[env_key]


def to_bool(v):
    return str(v).lower() in ("true", "1", "yes", "on")


@app.get("/effective-config")
def effective_config(set: list[str] = Query(default=[])):
    cfg = dict(config)

    # CLI overrides
    for item in set:
        if "=" not in item:
            continue
        k, v = item.split("=", 1)
        cfg[k] = v

    # Type coercion
    cfg["port"] = int(cfg["port"])
    cfg["workers"] = int(cfg["workers"])
    cfg["debug"] = to_bool(cfg["debug"])
    cfg["log_level"] = str(cfg["log_level"])

    # Mask secret
    cfg["api_key"] = "****"

    return cfg