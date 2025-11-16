import random
from datetime import datetime, timezone

from models import PRReviewer, PRStatus, PullRequest
from services.user_service import get_active_team_members, get_user
from sqlmodel import Session, select


def create_pr(db: Session, pr_id: str, pr_name: str, author_id: str) -> PullRequest:
    existing_pr = db.exec(
        select(PullRequest).where(PullRequest.pull_request_id == pr_id)
    ).first()
    if existing_pr:
        raise ValueError("PR_EXISTS")

    author = get_user(db, author_id)

    candidates = get_active_team_members(
        db, author.team_name, exclude_user_id=author_id
    )

    reviewers = random.sample(candidates, min(2, len(candidates))) if candidates else []

    pr = PullRequest(
        pull_request_id=pr_id,
        pull_request_name=pr_name,
        author_id=author_id,
        status=PRStatus.OPEN,
        created_at=datetime.now(timezone.utc),
    )
    pr.reviewers = reviewers
    db.add(pr)
    db.commit()
    db.refresh(pr)
    return pr


def merge_pr(db: Session, pr_id: str) -> PullRequest:
    pr = db.exec(
        select(PullRequest).where(PullRequest.pull_request_id == pr_id)
    ).first()
    if not pr:
        raise ValueError("NOT_FOUND")

    if pr.status == PRStatus.MERGED:
        return pr

    pr.status = PRStatus.MERGED
    pr.merged_at = datetime.now(timezone.utc)
    db.add(pr)
    db.commit()
    db.refresh(pr)
    return pr


def reassign_reviewer(
    db: Session, pr_id: str, old_user_id: str
) -> tuple[PullRequest, str]:
    pr = db.exec(
        select(PullRequest).where(PullRequest.pull_request_id == pr_id)
    ).first()
    if not pr:
        raise ValueError("NOT_FOUND")

    if pr.status == PRStatus.MERGED:
        raise ValueError("PR_MERGED")

    db.refresh(pr, ["reviewers"])

    if old_user_id not in [r.user_id for r in pr.reviewers]:
        raise ValueError("NOT_ASSIGNED")

    old_reviewer = get_user(db, old_user_id)

    existing_reviewer_ids = {r.user_id for r in pr.reviewers}
    candidates = [
        u
        for u in get_active_team_members(
            db, old_reviewer.team_name, exclude_user_id=old_user_id
        )
        if u.user_id not in existing_reviewer_ids
    ]

    if not candidates:
        raise ValueError("NO_CANDIDATE")

    new_reviewer = random.choice(candidates)

    reviewer_link = db.exec(
        select(PRReviewer).where(
            PRReviewer.pull_request_id == pr_id, PRReviewer.user_id == old_user_id
        )
    ).first()
    if reviewer_link:
        db.delete(reviewer_link)

    new_link = PRReviewer(pull_request_id=pr_id, user_id=new_reviewer.user_id)
    db.add(new_link)

    db.commit()
    db.refresh(pr, ["reviewers"])
    return pr, new_reviewer.user_id


def get_prs_by_reviewer(db: Session, user_id: str) -> list[PullRequest]:
    user = get_user(db, user_id)
    db.refresh(user, ["reviewed_prs"])
    return list(user.reviewed_prs)
