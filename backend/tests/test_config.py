import importlib


def test_settings_loads_required_environment_variables(monkeypatch):
    monkeypatch.setenv("MONGODB_URI", "mongodb://localhost:27017/testdb")
    monkeypatch.setenv("MONGODB_DB_NAME", "testdb")
    monkeypatch.setenv("JWT_SECRET_KEY", "secret123")
    monkeypatch.setenv("EMERGENT_LLM_KEY", "dummykey")

    import backend.app.core.config as config
    importlib.reload(config)

    settings = config.AppSettings()
    assert settings.mongodb_uri == "mongodb://localhost:27017/testdb"
    assert settings.jwt_secret_key == "secret123"
    assert settings.emergent_llm_key == "dummykey"
