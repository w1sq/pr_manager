from typing import List

from models import Team, User
from schemas import TeamMember
from sqlmodel import Session, select


def create_team(db: Session, team_name: str, members: List[TeamMember]):
    existing_team = db.exec(select(Team).where(Team.team_name == team_name)).first()
    if existing_team:
        raise ValueError("TEAM_EXISTS")

    team = Team(team_name=team_name)
    db.add(team)
    db.flush()

    for member in members:
        user = db.exec(select(User).where(User.user_id == member.user_id)).first()
        if user:
            user.username = member.username
            user.is_active = member.is_active
            user.team_name = team_name
        else:
            user = User(
                user_id=member.user_id,
                username=member.username,
                is_active=member.is_active,
                team_name=team_name,
            )
            db.add(user)

    db.commit()
    db.refresh(team)
    return team


def get_team(db: Session, team_name: str) -> Team:
    team = db.exec(select(Team).where(Team.team_name == team_name)).first()
    if not team:
        raise ValueError("NOT_FOUND")
    return team
