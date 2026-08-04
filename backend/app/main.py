from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import api_v1_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger

settings = get_settings()
configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("%s starting up (env=%s)", settings.app_name, settings.app_env)
    yield
    logger.info("%s shutting down", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    # Deliberately NOT wired to settings.debug: FastAPI/Starlette's debug
    # mode returns raw tracebacks as the HTTP response body for unhandled
    # exceptions, bypassing our custom exception handlers entirely.
    # Rules.md -> Error Handling: "Never expose internal stack traces to
    # users" is a hard requirement, not something that should be
    # controllable via a general-purpose logging verbosity flag.
    debug=False,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(api_v1_router, prefix=settings.api_v1_prefix)
