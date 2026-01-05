from sqlmodel import create_engine, SQLModel
import os

# SQLite 資料庫（Render 上使用 /tmp 以避免寫入只讀檔案系統）
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./weather.db")
connect_args = {"check_same_thread": False}
engine = create_engine(DATABASE_URL, echo=True, connect_args=connect_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)