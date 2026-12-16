# Froject — проект архитектуры приложения

**3.3 КТ 3 · актуализировано по КТ 2 и техничке**

Существующий Froject — кликабельный статический frontend-прототип с данными в localStorage и без сетевого API. В макете Smart Scheduling демонстрируется заранее заданными окнами. Целевая архитектура ниже проектируется для перехода к общему серверному хранению; перечисленные функции являются проектными контрактами, а не описанием уже реализованного бэкенда.

## 1. Границы проектирования

В текущую трассируемость входят US-1–US-4 и FR-06, FR-08, FR-09, FR-10 из КТ 2. FR-05 (модель данных и API) и FR-07 (сквозной тест) поддерживаются модулем `storage`, контрактами API и тестируемыми интерфейсами. Чат, почта и диаграмма Ганта существуют в прототипе или общем видении продукта, но не входят в четыре истории текущего инкремента.

## 2. Декомпозиция и принципы

Целевая архитектура разделена на frontend, клиент API, серверные доменные модули, сквозной контроль доступа и серверное хранение. Каждый модуль имеет одну ответственность; соседние модули используют только публичные контракты.

| Модуль | Ответственность | Зависимости |
|---|---|---|
| `app-ui` — Пользовательский интерфейс | Экраны задач, команды, календаря и подбора встречи; формы, навигация, RU/EN и отображение ошибок. | api-client |
| `api-client` — Клиент API | HTTP/JSON-запросы, передача параметров, нормализация ответов и ошибок. Не содержит бизнес-правил. | серверные API endpoints |
| `access` — Доступ и права | Проверка membership, роли и разрешения на чтение проекта, изменение задач, управление командой и событиями. | storage |
| `tasks` — Задачи | Создание и редактирование задач, валидация полей, статусы, исполнитель и срок. | access, storage |
| `team` — Участники и роли | Приглашения по email, принятие и отмена приглашения, роли, состав команды и рабочие часы участников. | access, storage |
| `calendar` — Общий календарь | CRUD событий, недельный и месячный диапазоны, объединение событий с задачами-дедлайнами, занятые интервалы. | access, tasks, storage |
| `scheduling` — Smart Scheduling | Правила поиска общих свободных окон с учётом событий и рабочих часов; добавление выбранного окна через calendar. Без ИИ в FR-10. | access, team, calendar |
| `storage` — Серверное хранение | Репозитории сущностей, транзакции и запросы к серверной базе данных. Скрывает SQL/ORM от доменных модулей. | серверная база данных |

**Ключевые решения:**

- `app-ui` обращается к серверу только через `api-client` и не содержит бизнес-правил.
- `access` проверяет права на сервере для каждой операции; скрытие кнопки в UI не считается защитой.
- `calendar` получает задачи со сроками через `tasks.listTasks()` и объединяет их с событиями.
- `scheduling` использует `team` и `calendar`, но не обращается к базе напрямую. В FR-10 работает на правилах; ИИ-вариант FR-13 может быть добавлен без изменения UI-контракта.
- `storage` скрывает базу и ORM; общие рабочие данные не сохраняются только в localStorage.

## 3. Схема архитектуры

Стрелка `A → B` означает: A вызывает публичный интерфейс B.

```mermaid
flowchart TB
  UI["app-ui<br/>Экраны и формы"] --> CLIENT["api-client<br/>HTTP / JSON"]
  CLIENT --> TASKS["tasks<br/>FR-06"]
  CLIENT --> TEAM["team<br/>FR-08"]
  CLIENT --> CAL["calendar<br/>FR-09"]
  CLIENT --> SCHED["scheduling<br/>FR-10, правила"]
  TASKS --> ACCESS["access<br/>Права и membership"]
  TEAM --> ACCESS
  CAL --> ACCESS
  SCHED --> ACCESS
  CAL --> TASKS
  SCHED --> TEAM
  SCHED --> CAL
  TASKS --> STORE["storage<br/>Серверные репозитории"]
  TEAM --> STORE
  CAL --> STORE
  ACCESS --> STORE
  STORE --> DB[("Серверная БД")]
```

## 4. Основные типы данных

- `Task: id, projectId, title, description, status, assigneeId, dueDate.`
- `Member: id, userId, projectId, role, workingHours; Role: manager | member.`
- `Invite: id, projectId, email, role, status, token.`
- `Event: id, projectId, title, startsAt, endsAt, participantIds.`
- `CalendarItem: kind, id, title, startsAt, endsAt; kind принимает task или event.`
- `MeetingRequest: projectId, participantIds, durationMin, searchFrom, searchTo.`
- `MeetingSlot: startsAt, endsAt, reason.`

## 5. Интерфейсы модулей

Ниже указаны проектные контракты: имя функции, входные данные и результат. Это целевые интерфейсы для реализации, а не список уже существующих функций прототипа.

| Модуль | Функция | Вход | Выход |
|---|---|---|---|
| `app-ui` | `render(viewModel)` | viewModel: ViewModel — данные экрана, локализованные строки и состояние UI | void — обновлённый интерфейс |
| `api-client` | `request(method, path, body)` | method: HTTP-метод; path: string; body: объект или null | Promise<Object> — данные ответа или нормализованная ошибка |
| `access` | `authorize(userId, projectId, permission)` | userId, projectId: string; permission: project:read \| task:write \| team:manage \| event:write | void — разрешено; иначе AccessDeniedError |
| `tasks` | `createTask(actorId, projectId, input)` | actorId, projectId: string; input: TaskDraft | Task — созданная задача с id |
| `tasks` | `updateTask(actorId, taskId, patch)` | actorId, taskId: string; patch: Partial<Task> | Task — обновлённая задача |
| `tasks` | `listTasks(actorId, projectId)` | actorId, projectId: string | Task[] — задачи доступного проекта |
| `team` | `inviteMember(actorId, projectId, input)` | actorId, projectId: string; input: email и role | Invite — созданное приглашение |
| `team` | `cancelInvite(actorId, inviteId)` | actorId, inviteId: string | Invite — приглашение со статусом cancelled |
| `team` | `acceptInvite(userId, token)` | userId, token: string | Member — участник, связанный с проектом |
| `team` | `listMembers(actorId, projectId)` | actorId, projectId: string | Member[] — состав и рабочие часы участников |
| `calendar` | `createEvent(actorId, projectId, input)` | actorId, projectId: string; input: EventDraft | Event — созданное событие |
| `calendar` | `updateEvent(actorId, eventId, patch)` | actorId, eventId: string; patch: Partial<Event> | Event — обновлённое событие |
| `calendar` | `deleteEvent(actorId, eventId)` | actorId, eventId: string | void — событие удалено |
| `calendar` | `listCalendar(actorId, projectId, range, view)` | actorId, projectId: string; range: DateRange; view: week \| month | CalendarItem[] — события и задачи со сроками |
| `calendar` | `getBusySlots(actorId, projectId, memberIds, range)` | actorId, projectId: string; memberIds: string[]; range: DateRange | BusySlot[] — занятые интервалы выбранных участников |
| `scheduling` | `proposeMeetingSlots(actorId, request)` | actorId: string; request: MeetingRequest | MeetingSlot[] — от 0 до 3 свободных окон в рабочие часы |
| `scheduling` | `scheduleMeeting(actorId, request, slot)` | actorId: string; request: MeetingRequest; slot: MeetingSlot | Event — встреча в общем календаре |
| `storage` | `findById(entityType, id)` | entityType: string; id: string | Entity или null — найденная сущность |
| `storage` | `save(entityType, entity)` | entityType: string; entity: Entity с id | Entity — сохранённая сущность |
| `storage` | `query(entityType, filter)` | entityType: string; filter: объект условий | Entity[] — результат запроса |
| `storage` | `delete(entityType, id)` | entityType: string; id: string | void — сущность удалена |

**Общие ошибки:** `ValidationError` — некорректный вход; `NotFoundError` — сущность не найдена; `AccessDeniedError` — нет права на операцию; `StorageError` — сбой хранения. `api-client` передаёт структуру ошибки, а `app-ui` показывает понятное сообщение без внутреннего стека.

## 6. Таблица трассируемости «требование → модуль → функция»

| US / FR | Требование | Модуль | Функции |
|---|---|---|---|
| US-1 / FR-06 | Создание и редактирование задач | tasks + access + storage | `createTask()`, `updateTask()`, `listTasks()`, `authorize()`, `save()`, `query()` |
| US-2 / FR-08 | Приглашения, состав команды и роли | team + access + storage | `inviteMember()`, `cancelInvite()`, `acceptInvite()`, `listMembers()`, `authorize()`, `save()`, `query()` |
| US-3 / FR-09 | События и задачи в общем календаре | calendar + tasks + access + storage | `createEvent()`, `updateEvent()`, `deleteEvent()`, `listCalendar()`, `listTasks()`, `authorize()`, `save()`, `query()`, `delete()` |
| US-4 / FR-10 | Свободные окна и создание встречи | scheduling + team + calendar + access | `proposeMeetingSlots()`, `scheduleMeeting()`, `listMembers()`, `getBusySlots()`, `createEvent()`, `authorize()` |

**Проверка полноты:** каждая из четырёх user stories связана с серверными модулями и функциями. `app-ui`, `api-client`, `access` и `storage` являются поддерживающими модулями этих сценариев, а не отдельными функциями без требований.

## 7. Самопроверка по рубрике КТ 3

| Критерий | Как выполнен | Баллы по рубрике |
|---|---|---|
| Не менее 4 user stories с DoD и проверкой INVEST | 4 истории из КТ 2; у каждой 6 DoD; сохранены оценки 3/3/5/5 SP | 6 |
| 2–3 нефункциональных ограничения | 3 ограничения: API, серверные данные и права, адаптивность/RU-EN | 3 |
| Осмысленные модули и схема связей | 8 модулей клиент-серверной архитектуры и схема зависимостей | 5 |
| Интерфейсы: имя, вход, выход | 21 проектный контракт для всех модулей | 4 |
| Таблица трассируемости | Все 4 US и связанные FR связаны с модулями и функциями | 2 |

**Итого по самопроверке: 20/20.** Окончательную оценку выставляет преподаватель.
