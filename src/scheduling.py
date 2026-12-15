"""Rule-based Smart Scheduling for Froject (FR-10).

The service implements the public contracts from KT3:
``proposeMeetingSlots(actorId, request)`` and
``scheduleMeeting(actorId, request, slot)``.

Dependencies on access, team and calendar are injected through small
protocols. The module therefore contains business rules, but does not know
anything about HTTP, a database or the JavaScript frontend.
"""

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import Protocol


class ValidationError(ValueError):
    """Raised when a meeting request or selected slot is invalid."""


@dataclass(frozen=True)
class WorkingHours:
    """Local working hours; weekdays use Monday=0, Sunday=6."""

    start: time
    end: time
    weekdays: frozenset[int] = field(
        default_factory=lambda: frozenset(range(7))
    )

    def __post_init__(self) -> None:
        if self.start >= self.end:
            raise ValidationError(
                "Working hours must end after they start."
            )
        if not self.weekdays or any(
            not isinstance(day, int) or day < 0 or day > 6
            for day in self.weekdays
        ):
            raise ValidationError("Weekdays must be integers from 0 to 6.")


@dataclass(frozen=True)
class Member:
    id: str
    userId: str
    projectId: str
    role: str
    workingHours: WorkingHours


@dataclass(frozen=True)
class MeetingRequest:
    projectId: str
    participantIds: tuple[str, ...]
    durationMin: int
    searchFrom: datetime
    searchTo: datetime


@dataclass(frozen=True)
class MeetingSlot:
    startsAt: datetime
    endsAt: datetime
    reason: str


@dataclass(frozen=True)
class DateRange:
    start: datetime
    end: datetime


@dataclass(frozen=True)
class BusySlot:
    userId: str
    startsAt: datetime
    endsAt: datetime


@dataclass(frozen=True)
class EventDraft:
    title: str
    startsAt: datetime
    endsAt: datetime
    participantIds: tuple[str, ...]


@dataclass(frozen=True)
class Event:
    id: str
    projectId: str
    title: str
    startsAt: datetime
    endsAt: datetime
    participantIds: tuple[str, ...]


class Access(Protocol):
    def authorize(
        self, userId: str, projectId: str, permission: str
    ) -> None:
        """Allow the operation or raise an access error."""


class Team(Protocol):
    def listMembers(self, actorId: str, projectId: str) -> list[Member]:
        """Return project members and their working hours."""


class Calendar(Protocol):
    def getBusySlots(
        self,
        actorId: str,
        projectId: str,
        memberIds: tuple[str, ...],
        dateRange: DateRange,
    ) -> list[BusySlot]:
        """Return busy intervals for the selected project members."""

    def createEvent(
        self, actorId: str, projectId: str, eventDraft: EventDraft
    ) -> Event:
        """Create an event in the shared project calendar."""


class SchedulingService:
    """Find common free slots and add the selected slot to the calendar."""

    SLOT_LIMIT = 3

    def __init__(
        self,
        access: Access,
        team: Team,
        calendar: Calendar,
        slot_step_minutes: int = 15,
    ) -> None:
        if (
            isinstance(slot_step_minutes, bool)
            or not isinstance(slot_step_minutes, int)
            or slot_step_minutes <= 0
        ):
            raise ValidationError("Slot step must be a positive integer.")
        self._access = access
        self._team = team
        self._calendar = calendar
        self._slot_step = timedelta(minutes=slot_step_minutes)

    def proposeMeetingSlots(
        self, actorId: str, request: MeetingRequest
    ) -> list[MeetingSlot]:
        """Return up to three earliest common slots in working hours.

        Intervals are half-open: an event ending at 10:00 does not block a
        meeting starting at 10:00. Only selected participants' events are
        considered. Empty availability is a valid result, not an exception.
        """
        self._validate_request(request)
        self._access.authorize(actorId, request.projectId, "project:read")
        members = self._selected_members(actorId, request)
        busy_slots = self._get_busy_slots(actorId, request)

        proposals: list[MeetingSlot] = []
        current_day = request.searchFrom.date()
        last_day = request.searchTo.date()
        duration = timedelta(minutes=request.durationMin)

        while current_day <= last_day:
            common_start, common_end = self._common_working_range(
                current_day, request, members
            )
            candidate_start = common_start
            while candidate_start + duration <= common_end:
                candidate_end = candidate_start + duration
                if not self._is_busy(
                    candidate_start, candidate_end, busy_slots
                ):
                    proposals.append(
                        MeetingSlot(
                            startsAt=candidate_start,
                            endsAt=candidate_end,
                            reason=(
                                "Все участники свободны; интервал входит "
                                "в их рабочие часы."
                            ),
                        )
                    )
                    if len(proposals) == self.SLOT_LIMIT:
                        return proposals
                candidate_start += self._slot_step
            current_day += timedelta(days=1)

        return proposals

       def scheduleMeeting(
        self,
        actorId: str,
        request: MeetingRequest,
        slot: MeetingSlot,
        ) -> Event:
        """Create an event if the selected slot is still available."""
        self._validate_request(request)
        self._validate_slot(request, slot)
        self._access.authorize(actorId, request.projectId, "event:write")
        self._access.authorize(actorId, request.projectId, "project:read")

        members = self._selected_members(actorId, request)
        busy_slots = self._get_busy_slots(actorId, request)

        working_start, working_end = self._common_working_range(
            slot.startsAt.date(),
            request,
            members,
        )
        within_working_hours = (
            working_start <= slot.startsAt
            and slot.endsAt <= working_end
        )

        if not within_working_hours or self._is_busy(
            slot.startsAt,
            slot.endsAt,
            busy_slots,
        ):
            raise ValidationError(
                "Selected slot is outside working hours "
                "or no longer available."
            )

        return self._calendar.createEvent(
            actorId,
            request.projectId,
            EventDraft(
                title="Встреча Froject",
                startsAt=slot.startsAt,
                endsAt=slot.endsAt,
                participantIds=request.participantIds,
            ),
        )

    def _selected_members(
        self, actorId: str, request: MeetingRequest
    ) -> list[Member]:
        project_members = self._team.listMembers(
            actorId, request.projectId
        )
        members_by_id = {
            member.userId: member
            for member in project_members
            if member.projectId == request.projectId
        }
        missing = [
            user_id
            for user_id in request.participantIds
            if user_id not in members_by_id
        ]
        if missing:
            raise ValidationError(
                "Participants are not members of the project: "
                + ", ".join(missing)
            )
        return [
            members_by_id[user_id] for user_id in request.participantIds
        ]

    def _get_busy_slots(
        self, actorId: str, request: MeetingRequest
    ) -> list[BusySlot]:
        busy_slots = self._calendar.getBusySlots(
            actorId,
            request.projectId,
            request.participantIds,
            DateRange(request.searchFrom, request.searchTo),
        )
        selected = set(request.participantIds)
        for slot in busy_slots:
            self._validate_datetime(slot.startsAt, "Busy slot start")
            self._validate_datetime(slot.endsAt, "Busy slot end")
            if slot.endsAt <= slot.startsAt:
                raise ValidationError(
                    "Busy slot must end after it starts."
                )
        return [slot for slot in busy_slots if slot.userId in selected]

    @staticmethod
    def _common_working_range(
        current_day: date,
        request: MeetingRequest,
        members: list[Member],
    ) -> tuple[datetime, datetime]:
        common_start = request.searchFrom
        common_end = request.searchTo
        timezone = request.searchFrom.tzinfo

        for member in members:
            hours = member.workingHours
            if current_day.weekday() not in hours.weekdays:
                return common_start, common_start
            work_start = datetime.combine(
                current_day, hours.start, tzinfo=timezone
            )
            work_end = datetime.combine(
                current_day, hours.end, tzinfo=timezone
            )
            common_start = max(common_start, work_start)
            common_end = min(common_end, work_end)

        return common_start, common_end

    @staticmethod
    def _is_busy(
        startsAt: datetime,
        endsAt: datetime,
        busy_slots: list[BusySlot],
    ) -> bool:
        return any(
            startsAt < busy.endsAt and busy.startsAt < endsAt
            for busy in busy_slots
        )

    @classmethod
    def _validate_request(cls, request: MeetingRequest) -> None:
        if not isinstance(request.projectId, str) or not request.projectId.strip():
            raise ValidationError("Project id is required.")
        if not request.participantIds:
            raise ValidationError("At least one participant is required.")
        if any(
            not isinstance(user_id, str) or not user_id.strip()
            for user_id in request.participantIds
        ):
            raise ValidationError("Participant ids must be non-empty strings.")
        if len(set(request.participantIds)) != len(request.participantIds):
            raise ValidationError("Participants must not contain duplicates.")
        if (
            isinstance(request.durationMin, bool)
            or not isinstance(request.durationMin, int)
            or request.durationMin <= 0
        ):
            raise ValidationError("Duration must be a positive integer.")
        cls._validate_datetime(request.searchFrom, "Search start")
        cls._validate_datetime(request.searchTo, "Search end")
        if request.searchFrom >= request.searchTo:
            raise ValidationError("Search range must end after it starts.")

    @classmethod
    def _validate_slot(
        cls, request: MeetingRequest, slot: MeetingSlot
    ) -> None:
        cls._validate_datetime(slot.startsAt, "Slot start")
        cls._validate_datetime(slot.endsAt, "Slot end")
        expected_duration = timedelta(minutes=request.durationMin)
        if slot.endsAt - slot.startsAt != expected_duration:
            raise ValidationError(
                "Slot duration must match the meeting request."
            )
        if (
            slot.startsAt < request.searchFrom
            or slot.endsAt > request.searchTo
        ):
            raise ValidationError("Slot must be inside the search range.")

    @staticmethod
    def _validate_datetime(value: datetime, field_name: str) -> None:
        if not isinstance(value, datetime):
            raise ValidationError(f"{field_name} must be a datetime.")
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValidationError(f"{field_name} must include a timezone.")
