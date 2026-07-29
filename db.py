import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base

DEFAULT_DB = os.path.join(os.path.dirname(__file__), "data", "pipe_db.sqlite")

def init_engine_and_session(db_path=None):
    db_path = db_path or DEFAULT_DB
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    engine = create_engine(f"sqlite:///{db_path}", echo=False, future=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return engine, Session

# 全局初始化示例
engine, Session = init_engine_and_session()
