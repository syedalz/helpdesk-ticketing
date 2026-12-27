from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (importing this registers the tables on Base)
from app.database import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Creates any missing tables. It does not change tables that already exist.
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Help Desk Ticketing", lifespan=lifespan)
