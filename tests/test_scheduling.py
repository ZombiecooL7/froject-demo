from datetime import datetime, time, timezone

import pytest

from src.scheduling import (
    BusySlot,
    Event,
    Member,
    MeetingRequest,
    MeetingSlot,
    SchedulingService,
    ValidationError,
    WorkingHours,
)


UTC = timezone.utc
PROJECT_ID = "project-1"
ACTOR_ID = "manager-1"


def at(hour: int, minute: int = 0, day: int = 15) -> datetime:
    """Return an aware UTC datetime; 15 June 2026 is a Monday."""
    return datetime(2026, 6, day, hour, minute, tzinfo=UTC)


def member(
    user_id: str,
    start: int = 9,
    end: int = 17,
    weekdays: frozenset[int] = frozenset(range(7)),
) -> Member:
    return Member(
        id=f"member-{user_id}",
        userId=user_id,
        projectId=PROJECT_ID,
        role="member",
        workingHours=WorkingHours(
            start=time(start),
            end=time(end),
            weekdays=weekdays,
        ),
    )


def request(
    participants: tuple[str, ...] = ("user-1", "user-2"),
    duration: int = 30,
    start: datetime | None = None,
    end: datetime | None = None,
) -> MeetingRequest:
    return MeetingRequest(
        projectId=PROJECT_ID,
        participantIds=participants,
        durationMin=duration,
        searchFrom=start or at(9),
        searchTo=end or at(12),
    )


class FakeAccess:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, str]] = []
        self.denied_permissions: set[str] = set()

    def authorize(
        self, user_id: str, project_id: str, permission: str
    ) -> None:
        self.calls.append((user_id, project_id, permission))
        if permission in self.denied_permissions:
            raise PermissionError(f"Permission denied: {permission}")


class FakeTeam:
    def __init__(self, members: list[Member]) -> None:
        self.members = members

    def listMembers(self, actor_id: str, project_id: str) -> list[Member]:
        return self.members


class FakeCalendar:
    def __init__(self, busy_slots: list[BusySlot]) -> None:
        self.busy_slots = busy_slots
        self.created_drafts = []

    def getBusySlots(
        self, actor_id, project_id, member_ids, date_range
    ) -> list[BusySlot]:
        return self.busy_slots

    def createEvent(self, actor_id, project_id, event_draft) -> Event:
        self.created_drafts.append(event_draft)
        return Event(
            id=f"event-{len(self.created_drafts)}",
            projectId=project_id,
            title=event_draft.title,
            startsAt=event_draft.startsAt,
            endsAt=event_draft.endsAt,
            participantIds=event_draft.participantIds,
        )


def make_service(
    members: list[Member] | None = None,
    busy_slots: list[BusySlot] | None = None,
    step: int = 30,
) -> tuple[SchedulingService, FakeCalendar, FakeAccess]:
    access = FakeAccess()
    calendar = FakeCalendar(busy_slots or [])
    service = SchedulingService(
        access=access,
        team=FakeTeam(members or [member("user-1"), member("user-2")]),
        calendar=calendar,
        slot_step_minutes=step,
    )
    return service, calendar, access


def test_proposes_slots_skipping_busy_interval_and_adjacent_boundary():
    service, _, _ = make_service(
        busy_slots=[BusySlot("user-1", at(9, 30), at(10))]
    )

    result = service.proposeMeetingSlots(ACTOR_ID, request())

    assert [(slot.startsAt, slot.endsAt) for slot in result] == [
        (at(9), at(9, 30)),
        (at(10), at(10, 30)),
        (at(10, 30), at(11)),
    ]


def test_uses_intersection_of_participants_working_hours():
    service, _, _ = make_service(
        members=[
            member("user-1", start=9, end=17),
            member("user-2", start=10, end=12),
        ],
        step=60,
    )

    result = service.proposeMeetingSlots(
        ACTOR_ID,
        request(duration=60, start=at(8), end=at(18)),
    )

    assert [(slot.startsAt, slot.endsAt) for slot in result] == [
        (at(10), at(11)),
        (at(11), at(12)),
    ]


def test_returns_no_more_than_three_chronological_slots():
    service, _, _ = make_service()

    result = service.proposeMeetingSlots(ACTOR_ID, request())

    assert len(result) == 3
    assert result == sorted(result, key=lambda slot: slot.startsAt)


def test_returns_empty_list_when_no_common_slot_exists():
    service, _, _ = make_service(
        busy_slots=[BusySlot("user-2", at(9), at(12))]
    )

    result = service.proposeMeetingSlots(ACTOR_ID, request())

    assert result == []


def test_ignores_busy_interval_of_unselected_participant():
    service, _, _ = make_service(
        busy_slots=[BusySlot("user-3", at(9), at(12))]
    )

    result = service.proposeMeetingSlots(ACTOR_ID, request())

    assert len(result) == 3


def test_nonworking_day_produces_no_slots():
    monday_only = frozenset({0})
    service, _, _ = make_service(
        members=[
            member("user-1", weekdays=monday_only),
            member("user-2", weekdays=monday_only),
        ]
    )
    tuesday_request = request(start=at(9, day=16), end=at(12, day=16))

    result = service.proposeMeetingSlots(ACTOR_ID, tuesday_request)

    assert result == []


@pytest.mark.parametrize("duration", [0, -30, True])
def test_rejects_invalid_duration(duration):
    service, _, _ = make_service()

    with pytest.raises(ValidationError, match="Duration"):
        service.proposeMeetingSlots(
            ACTOR_ID, request(duration=duration)
        )


def test_rejects_empty_or_invalid_search_range():
    service, _, _ = make_service()

    with pytest.raises(ValidationError, match="Search range"):
        service.proposeMeetingSlots(
            ACTOR_ID, request(start=at(12), end=at(9))
        )


def test_rejects_naive_datetimes():
    service, _, _ = make_service()
    naive_start = datetime(2026, 6, 15, 9)

    with pytest.raises(ValidationError, match="timezone"):
        service.proposeMeetingSlots(
            ACTOR_ID, request(start=naive_start)
        )


def test_rejects_participant_outside_project():
    service, _, _ = make_service()

    with pytest.raises(ValidationError, match="not members"):
        service.proposeMeetingSlots(
            ACTOR_ID, request(participants=("user-1", "unknown"))
        )


def test_access_denial_is_not_hidden():
    service, _, access = make_service()
    access.denied_permissions.add("project:read")

    with pytest.raises(PermissionError, match="project:read"):
        service.proposeMeetingSlots(ACTOR_ID, request())


def test_schedule_meeting_creates_event_for_selected_participants():
    service, calendar, access = make_service()
    meeting_request = request()
    selected = service.proposeMeetingSlots(ACTOR_ID, meeting_request)[0]

    event = service.scheduleMeeting(ACTOR_ID, meeting_request, selected)

    assert event.projectId == PROJECT_ID
    assert event.startsAt == at(9)
    assert event.endsAt == at(9, 30)
    assert event.participantIds == ("user-1", "user-2")
    assert len(calendar.created_drafts) == 1
    assert (ACTOR_ID, PROJECT_ID, "event:write") in access.calls


def test_schedule_meeting_rejects_slot_that_became_busy():
    service, calendar, _ = make_service()
    meeting_request = request()
    selected = MeetingSlot(
        startsAt=at(9),
        endsAt=at(9, 30),
        reason="manual selection",
    )
    calendar.busy_slots.append(BusySlot("user-1", at(9), at(10)))

    with pytest.raises(ValidationError, match="no longer available"):
        service.scheduleMeeting(ACTOR_ID, meeting_request, selected)

    assert calendar.created_drafts == []


def test_schedule_meeting_rejects_wrong_duration_without_creating_event():
    service, calendar, _ = make_service()
    selected = MeetingSlot(
        startsAt=at(9),
        endsAt=at(10),
        reason="wrong duration",
    )

    with pytest.raises(ValidationError, match="duration must match"):
        service.scheduleMeeting(ACTOR_ID, request(), selected)

    assert calendar.created_drafts == []


def test_schedule_meeting_keeps_slot_after_earlier_cancellation():
    service, calendar, _ = make_service(
        busy_slots=[BusySlot("user-1", at(9), at(9, 30))]
    )
    meeting_request = request()
    selected = service.proposeMeetingSlots(ACTOR_ID, meeting_request)[2]
    assert selected.startsAt == at(10, 30)

    calendar.busy_slots.clear()
    event = service.scheduleMeeting(ACTOR_ID, meeting_request, selected)

    assert event.startsAt == at(10, 30)
    assert event.endsAt == at(11)
