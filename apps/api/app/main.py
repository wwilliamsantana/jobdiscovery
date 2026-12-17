from typing import Literal
from fastapi import FastAPI, Response
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .database import ready
from .routes import router
from .resumes import router as resumes_router
from .jobs import router as jobs_router

app = FastAPI(title="Job Discovery", version="0.1.0")


app.include_router(resumes_router)
app.include_router(router)
app.include_router(jobs_router)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])


class Health(BaseModel):
    status: Literal["ok", "degraded"]
    database: Literal["ready", "unavailable"]


@app.get("/health")
def health(response: Response) -> Health:
    response.headers["Cache-Control"] = "no-store"
    try:
        if ready():
            return Health(status="ok", database="ready")
    except (SQLAlchemyError, RuntimeError):
        pass
    response.status_code = 503
    return Health(status="degraded", database="unavailable")
