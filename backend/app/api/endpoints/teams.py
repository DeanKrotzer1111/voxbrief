"""Team management and dashboard endpoints."""

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select

from backend.app.core.deps import CurrentUser, DbSession
from backend.app.models.action_item import ActionItem, ActionItemStatus
from backend.app.models.decision import Decision
from backend.app.models.meeting import Meeting
from backend.app.models.team import Team, team_members
from backend.app.models.user import User
from backend.app.schemas.team import TeamCreate, TeamDashboard, TeamResponse, TeamUpdate

router = APIRouter()


@router.get("", response_model=list[TeamResponse])
async def list_teams(db: DbSession, current_user: CurrentUser) -> list[TeamResponse]:
    """List all teams the current user belongs to."""
    result = await db.execute(
        select(Team)
        .join(team_members)
        .where(team_members.c.user_id == current_user.id)
    )
    teams = result.scalars().all()
    return [TeamResponse.model_validate(t) for t in teams]


@router.post("", response_model=TeamResponse, status_code=status.HTTP_201_CREATED)
async def create_team(
    payload: TeamCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> TeamResponse:
    """Create a new team."""
    team = Team(name=payload.name, description=payload.description)
    db.add(team)
    await db.flush()

    # Add creator as member
    member_ids = set(payload.member_ids)
    member_ids.add(current_user.id)

    for uid in member_ids:
        result = await db.execute(select(User).where(User.id == uid))
        user = result.scalar_one_or_none()
        if user:
            team.members.append(user)

    await db.flush()
    await db.refresh(team)
    return TeamResponse.model_validate(team)


@router.patch("/{team_id}", response_model=TeamResponse)
async def update_team(
    team_id: int,
    payload: TeamUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> TeamResponse:
    """Update team details."""
    result = await db.execute(select(Team).where(Team.id == team_id))
    team = result.scalar_one_or_none()
    if team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")

    if payload.name is not None:
        team.name = payload.name
    if payload.description is not None:
        team.description = payload.description

    await db.flush()
    await db.refresh(team)
    return TeamResponse.model_validate(team)


@router.get("/{team_id}/dashboard", response_model=TeamDashboard)
async def team_dashboard(
    team_id: int,
    db: DbSession,
    current_user: CurrentUser,
) -> TeamDashboard:
    """Get team dashboard metrics: meeting count, action item stats, etc."""
    result = await db.execute(select(Team).where(Team.id == team_id))
    team = result.scalar_one_or_none()
    if team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")

    # Meeting count
    meeting_count_q = select(func.count()).where(Meeting.team_id == team_id)
    total_meetings = (await db.execute(meeting_count_q)).scalar() or 0

    # Action items
    action_q = (
        select(func.count())
        .select_from(ActionItem)
        .join(Meeting)
        .where(Meeting.team_id == team_id)
    )
    total_actions = (await db.execute(action_q)).scalar() or 0

    completed_q = action_q.where(ActionItem.status == ActionItemStatus.COMPLETED)
    completed_actions = (await db.execute(completed_q)).scalar() or 0

    completion_rate = (completed_actions / total_actions * 100) if total_actions > 0 else 0.0

    # Decisions
    decision_q = (
        select(func.count())
        .select_from(Decision)
        .join(Meeting)
        .where(Meeting.team_id == team_id)
    )
    total_decisions = (await db.execute(decision_q)).scalar() or 0

    # Average duration
    avg_duration_q = select(func.avg(Meeting.duration_seconds)).where(
        Meeting.team_id == team_id, Meeting.duration_seconds.isnot(None)
    )
    avg_duration = (await db.execute(avg_duration_q)).scalar()

    return TeamDashboard(
        team_id=team_id,
        team_name=team.name,
        total_meetings=total_meetings,
        total_action_items=total_actions,
        completed_action_items=completed_actions,
        completion_rate=round(completion_rate, 1),
        total_decisions=total_decisions,
        average_meeting_duration=avg_duration,
    )
