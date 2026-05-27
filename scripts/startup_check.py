import importlib
import os

checks = [
    ("pydantic-settings", "pydantic_settings"),
    ("motor", "motor"),
    ("httpx", "httpx"),
    ("fastapi", "fastapi"),
]

print("Startup dependency checks:")
for package, module in checks:
    try:
        importlib.import_module(module)
        print(f"✅ {package} OK")
    except ImportError as exc:
        print(f"⚠️ {package} missing: {exc}")

for key in ["JWT_SECRET_KEY", "EMERGENT_LLM_KEY"]:
    if os.getenv(key):
        print(f"✅ {key} set")
    else:
        print(f"⚠️ {key} not set")

provider = os.getenv("AI_PROVIDER", "mock")
print(f"AI_PROVIDER={provider}")
