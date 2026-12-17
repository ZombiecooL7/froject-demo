"""Runnable demonstration of the Froject Smart Scheduling module."""

from datetime import datetime, time, timedelta, timezone

from src.scheduling import (
    BusySlot,
    Event,
    Member,
    MeetingRequest,
    SchedulingService,
    WorkingHours,
)


MSK = timezone(timedelta(hours=3), name="MSK")
PROJECT_ID = "demo-project"
ACTOR_ID = "manager"


def at(hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 6, 15, hour, minute, tzinfo=MSK)


class DemoAccess:
    def authorize(self, user_id, project_id, permission):
        return None


class DemoTeam:
    def listMembers(self, actor_id, project_id):
        weekdays = frozenset(range(5))
        return [
            Member(
                id="member-1",
                userId="user-1",
                projectId=PROJECT_ID,
                role="manager",
                workingHours=WorkingHours(time(9), time(17), weekdays),
            ),
            Member(
                id="member-2",
                userId="user-2",
                projectId=PROJECT_ID,
                role="member",
                workingHours=WorkingHours(time(10), time(18), weekdays),
            ),
        ]


class DemoCalendar:
    def __init__(self):
        self.busy_slots = [
            BusySlot("user-1", at(10, 30), at(11)),
            BusySlot("user-2", at(11, 30), at(12)),
        ]
        self.events = []

    def getBusySlots(self, actor_id, project_id, member_ids, date_range):
        return self.busy_slots

    def createEvent(self, actor_id, project_id, event_draft):
        event = Event(
            id=f"event-{len(self.events) + 1}",
            projectId=project_id,
            title=event_draft.title,
            startsAt=event_draft.startsAt,
            endsAt=event_draft.endsAt,
            participantIds=event_draft.participantIds,
        )
        self.events.append(event)
        return event


def main():
    calendar = DemoCalendar()
    service = SchedulingService(
        access=DemoAccess(),
        team=DemoTeam(),
        calendar=calendar,
        slot_step_minutes=30,
    )
    meeting_request = MeetingRequest(
        projectId=PROJECT_ID,
        participantIds=("user-1", "user-2"),
        durationMin=30,
        searchFrom=at(10),
        searchTo=at(13),
    )

    print("Froject — Smart Scheduling, демонстрация FR-10")
    print("Участники: user-1, user-2; длительность: 30 минут; МСК")
    print("\nСвободные окна:")
    slots = service.proposeMeetingSlots(ACTOR_ID, meeting_request)
    for index, slot in enumerate(slots, start=1):
        print(
            f"{index}. {slot.startsAt:%d.%m.%Y %H:%M}"
            f"–{slot.endsAt:%H:%M}"
        )

    if not slots:
        print("Общего свободного времени нет.")
        return

    event = service.scheduleMeeting(ACTOR_ID, meeting_request, slots[0])
    print("\nСоздано событие:")
    print(
        f"{event.id}: {event.title}, {event.startsAt:%H:%M}"
        f"–{event.endsAt:%H:%M}, участники: "
        + ", ".join(event.participantIds)
    )


if __name__ == "__main__":
    main()
