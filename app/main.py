from fastapi import FastAPI
from contextlib import asynccontextmanager

from core.database import engine, Base
from api.users import router as users_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(users_router)
