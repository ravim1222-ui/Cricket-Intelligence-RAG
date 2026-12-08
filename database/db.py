import os
from contextlib import contextmanager
from dotenv import load_dotenv
from psycopg_pool import ConnectionPool
load_dotenv()
pool=ConnectionPool(os.getenv("DATABASE_URL","postgresql://cricket:cricket@localhost:5432/cricket"),min_size=1,max_size=8)
@contextmanager
def conn():
    with pool.connection() as c: yield c
def init():
    from pathlib import Path
    with conn() as c:
        c.execute(Path("database/schema.sql").read_text()); c.commit()
