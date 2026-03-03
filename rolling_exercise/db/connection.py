from sqlmodel import Session, create_engine, SQLModel

sqlite_url = "postgresql://postgres:123456@localhost"
engine = create_engine(sqlite_url, echo=True) # echo=True logs the SQL for debugging

def get_session():
    with Session(engine) as session:
        yield session