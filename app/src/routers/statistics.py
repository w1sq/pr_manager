from database import get_db
from fastapi import APIRouter, Depends
from schemas import (
    OverallStats,
    PRAssignmentStats,
    StatisticsResponse,
    UserAssignmentStats,
)
from services.statistics_service import get_statistics
from sqlmodel import Session

router = APIRouter(prefix="/statistics", tags=["Statistics"])


@router.get("", response_model=StatisticsResponse)
def get_statistics_endpoint(db: Session = Depends(get_db)):
    (
        total_prs,
        open_prs,
        merged_prs,
        total_assignments,
        user_stats,
        pr_stats,
    ) = get_statistics(db)

    return StatisticsResponse(
        overall=OverallStats(
            total_prs=total_prs,
            open_prs=open_prs,
            merged_prs=merged_prs,
            total_assignments=total_assignments,
        ),
        by_user=[
            UserAssignmentStats(
                user_id=user_id, username=username, assignment_count=count
            )
            for user_id, username, count in user_stats
        ],
        by_pr=[
            PRAssignmentStats(
                pull_request_id=pr_id,
                pull_request_name=pr_name,
                reviewer_count=count,
            )
            for pr_id, pr_name, count in pr_stats
        ],
    )
