from collections import Counter
from typing import List, Tuple

from models import PRReviewer, PRStatus, PullRequest, User
from sqlmodel import Session, select, func


def get_statistics(
    db: Session,
) -> Tuple[int, int, int, int, List[Tuple[str, str, int]], List[Tuple[str, str, int]]]:
    total_prs = db.exec(select(func.count(PullRequest.pull_request_id))).one() or 0
    open_prs = (
        db.exec(
            select(func.count(PullRequest.pull_request_id)).where(
                PullRequest.status == PRStatus.OPEN
            )
        ).one()
        or 0
    )
    merged_prs = (
        db.exec(
            select(func.count(PullRequest.pull_request_id)).where(
                PullRequest.status == PRStatus.MERGED
            )
        ).one()
        or 0
    )

    total_assignments = db.exec(select(func.count(PRReviewer.user_id))).one() or 0

    all_assignments = db.exec(select(PRReviewer)).all()

    all_users = db.exec(select(User)).all()
    user_names = {user.user_id: user.username for user in all_users}

    user_counter = Counter()
    for assignment in all_assignments:
        user_counter[assignment.user_id] += 1

    user_stats = [
        (user_id, user_names.get(user_id, ""), count)
        for user_id, count in user_counter.items()
    ]
    user_stats.sort(key=lambda x: x[2], reverse=True)

    all_prs = db.exec(select(PullRequest)).all()
    pr_names = {pr.pull_request_id: pr.pull_request_name for pr in all_prs}

    pr_counter = Counter()
    for assignment in all_assignments:
        pr_counter[assignment.pull_request_id] += 1

    pr_stats = [
        (pr_id, pr_names.get(pr_id, ""), count) for pr_id, count in pr_counter.items()
    ]
    pr_stats.sort(key=lambda x: x[2], reverse=True)

    return total_prs, open_prs, merged_prs, total_assignments, user_stats, pr_stats
