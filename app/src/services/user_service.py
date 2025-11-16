from models import User
from sqlmodel import Session, select


def set_user_active(db: Session, user_id: str, is_active: bool) -> User:
    user = db.exec(select(User).where(User.user_id == user_id)).first()
    if not user:
        raise ValueError("NOT_FOUND")

    user.is_active = is_active
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user(db: Session, user_id: str) -> User:
    user = db.exec(select(User).where(User.user_id == user_id)).first()
    if not user:
        raise ValueError("NOT_FOUND")
    return user


def get_active_team_members(
    db: Session, team_name: str, exclude_user_id: str = None
) -> list[User]:
    statement = select(User).where(User.team_name == team_name, User.is_active == True)
    if exclude_user_id:
        statement = statement.where(User.user_id != exclude_user_id)
    return list(db.exec(statement).all())
