import os

from sqlmodel import Session, create_engine

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://pr_reviewer:pr_reviewer_pass@localhost:5432/pr_reviewer_db",
)

engine = create_engine(DATABASE_URL, echo=False)


def get_db():
    with Session(engine) as session:
        yield session
