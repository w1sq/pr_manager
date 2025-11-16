from database import get_db
from fastapi import APIRouter, Depends, HTTPException, status
from schemas import (
    CreatePRRequest,
    ErrorDetail,
    ErrorResponse,
    MergePRRequest,
    PullRequestResponse,
    PullRequestResponseWrapper,
    ReassignRequest,
    ReassignResponse,
)
from services.pr_service import create_pr, merge_pr, reassign_reviewer
from sqlmodel import Session

router = APIRouter(prefix="/pullRequest", tags=["PullRequests"])


@router.post(
    "/create",
    response_model=PullRequestResponseWrapper,
    status_code=status.HTTP_201_CREATED,
)
def create_pr_endpoint(request: CreatePRRequest, db: Session = Depends(get_db)):
    try:
        pr = create_pr(
            db, request.pull_request_id, request.pull_request_name, request.author_id
        )
        db.refresh(pr, ["reviewers"])
        return PullRequestResponseWrapper(
            pr=PullRequestResponse(
                pull_request_id=pr.pull_request_id,
                pull_request_name=pr.pull_request_name,
                author_id=pr.author_id,
                status=pr.status.value,
                assigned_reviewers=[r.user_id for r in pr.reviewers],
                createdAt=pr.created_at,
                mergedAt=pr.merged_at,
            )
        )
    except ValueError as e:
        error_code = str(e)
        if error_code == "PR_EXISTS":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=ErrorResponse(
                    error=ErrorDetail(code="PR_EXISTS", message="PR id already exists")
                ).model_dump(),
            )
        elif error_code == "NOT_FOUND":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=ErrorResponse(
                    error=ErrorDetail(code="NOT_FOUND", message="resource not found")
                ).model_dump(),
            )
        raise


@router.post("/merge", response_model=PullRequestResponseWrapper)
def merge_pr_endpoint(request: MergePRRequest, db: Session = Depends(get_db)):
    try:
        pr = merge_pr(db, request.pull_request_id)
        db.refresh(pr, ["reviewers"])
        return PullRequestResponseWrapper(
            pr=PullRequestResponse(
                pull_request_id=pr.pull_request_id,
                pull_request_name=pr.pull_request_name,
                author_id=pr.author_id,
                status=pr.status.value,
                assigned_reviewers=[r.user_id for r in pr.reviewers],
                createdAt=pr.created_at,
                mergedAt=pr.merged_at,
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


@router.post("/reassign", response_model=ReassignResponse)
def reassign_endpoint(request: ReassignRequest, db: Session = Depends(get_db)):
    try:
        pr, new_reviewer_id = reassign_reviewer(
            db, request.pull_request_id, request.old_user_id
        )
        return ReassignResponse(
            pr=PullRequestResponse(
                pull_request_id=pr.pull_request_id,
                pull_request_name=pr.pull_request_name,
                author_id=pr.author_id,
                status=pr.status.value,
                assigned_reviewers=[r.user_id for r in pr.reviewers],
                createdAt=pr.created_at,
                mergedAt=pr.merged_at,
            ),
            replaced_by=new_reviewer_id,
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
        elif error_code == "PR_MERGED":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=ErrorResponse(
                    error=ErrorDetail(
                        code="PR_MERGED", message="cannot reassign on merged PR"
                    )
                ).model_dump(),
            )
        elif error_code == "NOT_ASSIGNED":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=ErrorResponse(
                    error=ErrorDetail(
                        code="NOT_ASSIGNED",
                        message="reviewer is not assigned to this PR",
                    )
                ).model_dump(),
            )
        elif error_code == "NO_CANDIDATE":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=ErrorResponse(
                    error=ErrorDetail(
                        code="NO_CANDIDATE",
                        message="no active replacement candidate in team",
                    )
                ).model_dump(),
            )
        raise
