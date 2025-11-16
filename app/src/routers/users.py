from database import get_db
from fastapi import APIRouter, Depends, HTTPException, Query, status
from schemas import (
    ErrorDetail,
    ErrorResponse,
    GetReviewResponse,
    PullRequestShort,
    SetIsActiveRequest,
    UserResponse,
    UserResponseWrapper,
)
from services.pr_service import get_prs_by_reviewer
from services.user_service import get_user, set_user_active
from sqlmodel import Session

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/setIsActive", response_model=UserResponseWrapper)
def set_is_active(request: SetIsActiveRequest, db: Session = Depends(get_db)):
    try:
        user = set_user_active(db, request.user_id, request.is_active)
        return UserResponseWrapper(
            user=UserResponse(
                user_id=user.user_id,
                username=user.username,
                team_name=user.team_name,
                is_active=user.is_active,
            )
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


@router.get("/getReview", response_model=GetReviewResponse)
def get_review(
    user_id: str = Query(..., description="Идентификатор пользователя"),
    db: Session = Depends(get_db),
):
    try:
        user = get_user(db, user_id)
        prs = get_prs_by_reviewer(db, user_id)
        return GetReviewResponse(
            user_id=user_id,
            pull_requests=[
                PullRequestShort(
                    pull_request_id=pr.pull_request_id,
                    pull_request_name=pr.pull_request_name,
                    author_id=pr.author_id,
                    status=pr.status.value,
                )
                for pr in prs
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
