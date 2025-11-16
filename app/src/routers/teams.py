from database import get_db
from fastapi import APIRouter, Depends, HTTPException, status
from schemas import (
    ErrorDetail,
    ErrorResponse,
    TeamCreate,
    TeamResponse,
    TeamResponseWrapper,
)
from services.team_service import create_team, get_team
from sqlmodel import Session

router = APIRouter(prefix="/team", tags=["Teams"])


@router.post(
    "/add", response_model=TeamResponseWrapper, status_code=status.HTTP_201_CREATED
)
def add_team(team: TeamCreate, db: Session = Depends(get_db)):
    try:
        from schemas import TeamMember

        db_team = create_team(db, team.team_name, team.members)
        return TeamResponseWrapper(
            team=TeamResponse(
                team_name=db_team.team_name,
                members=[
                    TeamMember(
                        user_id=member.user_id,
                        username=member.username,
                        is_active=member.is_active,
                    )
                    for member in db_team.members
                ],
            )
        )
    except ValueError as e:
        error_code = str(e)
        if error_code == "TEAM_EXISTS":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ErrorResponse(
                    error=ErrorDetail(
                        code="TEAM_EXISTS", message="team_name already exists"
                    )
                ).model_dump(),
            )
        raise


@router.get("/get", response_model=TeamResponse)
def get_team_endpoint(team_name: str, db: Session = Depends(get_db)):
    try:
        from schemas import TeamMember

        db_team = get_team(db, team_name)
        return TeamResponse(
            team_name=db_team.team_name,
            members=[
                TeamMember(
                    user_id=member.user_id,
                    username=member.username,
                    is_active=member.is_active,
                )
                for member in db_team.members
            ],
        )
    except ValueError as e:
        error_code = str(e)
        if error_code == "NOT_FOUND":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=ErrorResponse(
                    error=ErrorDetail(code="NOT_FOUND", message="resource not found")
                ).model_dump(),
            )
        raise
