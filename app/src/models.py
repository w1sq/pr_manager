import enum
from datetime import datetime, timezone
from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel


class PRStatus(str, enum.Enum):
    OPEN = "OPEN"
    MERGED = "MERGED"


class PRReviewer(SQLModel, table=True):
    __tablename__ = "pr_reviewers"

    pull_request_id: str = Field(
        foreign_key="pull_requests.pull_request_id",
        ondelete="CASCADE",
        primary_key=True,
    )
    user_id: str = Field(
        foreign_key="users.user_id", ondelete="CASCADE", primary_key=True
    )


class TeamBase(SQLModel):
    team_name: str = Field(primary_key=True, index=True)


class Team(TeamBase, table=True):
    __tablename__ = "teams"

    created_at: Optional[datetime] = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    members: List["User"] = Relationship(
        back_populates="team", sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )


class UserBase(SQLModel):
    user_id: str = Field(primary_key=True, index=True)
    username: str
    team_name: str = Field(foreign_key="teams.team_name", ondelete="CASCADE")
    is_active: bool = Field(default=True)


class User(UserBase, table=True):
    __tablename__ = "users"

    team: Optional[Team] = Relationship(back_populates="members")
    authored_prs: List["PullRequest"] = Relationship(
        back_populates="author",
        sa_relationship_kwargs={"foreign_keys": "PullRequest.author_id"},
    )
    reviewed_prs: List["PullRequest"] = Relationship(
        back_populates="reviewers", link_model=PRReviewer
    )


class PullRequestBase(SQLModel):
    pull_request_id: str = Field(primary_key=True, index=True)
    pull_request_name: str
    author_id: str = Field(foreign_key="users.user_id")
    status: PRStatus = Field(default=PRStatus.OPEN)
    created_at: Optional[datetime] = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    merged_at: Optional[datetime] = None


class PullRequest(PullRequestBase, table=True):
    __tablename__ = "pull_requests"

    author: Optional[User] = Relationship(
        back_populates="authored_prs",
        sa_relationship_kwargs={"foreign_keys": "PullRequest.author_id"},
    )
    reviewers: List[User] = Relationship(
        back_populates="reviewed_prs", link_model=PRReviewer
    )
