from fastapi import FastAPI
from services.auth_service.app.api.routes import router
from services.auth_service.app.api.auth import router_auth
from services.auth_service.app.api.users import router_user


app = FastAPI(
    title="Auth Service",
    version="0.1.0"
)

app.include_router(router)
app.include_router(router_auth)
app.include_router(router_user)
