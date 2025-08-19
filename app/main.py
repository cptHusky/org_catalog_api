from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from fastapi.security import APIKeyHeader
from app.api.organizations import router as org_router
from app.api.buildings import router as bld_router
from app.api.activities import router as act_router

app = FastAPI(
    title="Org Catalog API",
    version="1.0.0",
    description="Справочник Организаций/Зданий/Деятельностей. Статический API ключ через X-API-Key."
)

app.include_router(org_router)
app.include_router(bld_router)
app.include_router(act_router)

api_key_header = APIKeyHeader(name="X-API-Key")

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    security_scheme = {
        "ApiKeyAuth": {
            "type": "apiKey",
            "name": "X-API-Key",
            "in": "header"
        }
    }
    openapi_schema["components"] = openapi_schema.get("components", {})
    openapi_schema["components"]["securitySchemes"] = security_scheme
    openapi_schema["security"] = [{"ApiKeyAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi
