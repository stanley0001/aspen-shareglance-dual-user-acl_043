from fastapi import FastAPI

from shareglance.routes import auth as auth_routes
from shareglance.routes import docs as docs_routes
from shareglance.routes import me as me_routes


app = FastAPI(title="shareglance")
app.include_router(auth_routes.router)
app.include_router(docs_routes.router)
app.include_router(me_routes.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
