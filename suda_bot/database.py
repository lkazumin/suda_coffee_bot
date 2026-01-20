from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from suda_bot.config import DATABASE_URL

Base = declarative_base()

# Initialize engine and session factory later to avoid issues during imports
def get_engine(database_url=None):
    url = database_url or DATABASE_URL
    if url is None:
        # Use in-memory database for testing
        url = "sqlite+aiosqlite:///:memory:"
    return create_async_engine(url)

def get_async_session(database_url=None):
    engine = get_engine(database_url)
    return async_sessionmaker(engine, expire_on_commit=False)

async def init_db(database_url=None):
    engine = get_engine(database_url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)