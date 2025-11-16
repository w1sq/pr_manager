from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail


class TeamMember(BaseModel):
    user_id: str
    username: str
    is_active: bool


class TeamCreate(BaseModel):
    team_name: str
    members: List[TeamMember]


class TeamResponse(BaseModel):
    team_name: str
    members: List[TeamMember]


class TeamResponseWrapper(BaseModel):
    team: TeamResponse


class UserResponse(BaseModel):
    user_id: str
    username: str
    team_name: str
    is_active: bool


class UserResponseWrapper(BaseModel):
    user: UserResponse


class SetIsActiveRequest(BaseModel):
    user_id: str
    is_active: bool


class PullRequestResponse(BaseModel):
    pull_request_id: str
    pull_request_name: str
    author_id: str
    status: str
    assigned_reviewers: List[str]
    createdAt: Optional[datetime] = None
    mergedAt: Optional[datetime] = None


class PullRequestResponseWrapper(BaseModel):
    pr: PullRequestResponse


class PullRequestShort(BaseModel):
    pull_request_id: str
    pull_request_name: str
    author_id: str
    status: str


class CreatePRRequest(BaseModel):
    pull_request_id: str
    pull_request_name: str
    author_id: str


class MergePRRequest(BaseModel):
    pull_request_id: str


class ReassignRequest(BaseModel):
    pull_request_id: str
    old_user_id: str


class ReassignResponse(BaseModel):
    pr: PullRequestResponse
    replaced_by: str


class GetReviewResponse(BaseModel):
    user_id: str
    pull_requests: List[PullRequestShort]


class UserAssignmentStats(BaseModel):
    user_id: str
    username: str
    assignment_count: int


class PRAssignmentStats(BaseModel):
    pull_request_id: str
    pull_request_name: str
    reviewer_count: int


class OverallStats(BaseModel):
    total_prs: int
    open_prs: int
    merged_prs: int
    total_assignments: int


class StatisticsResponse(BaseModel):
    overall: OverallStats
    by_user: List[UserAssignmentStats]
    by_pr: List[PRAssignmentStats]
