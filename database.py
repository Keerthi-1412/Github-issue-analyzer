from sqlmodel import SQLModel, create_engine

# Local SQLite file used as the issue cache
sqlite_file_name = "issues.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

# Allow the connection to be shared across FastAPI threads
connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
