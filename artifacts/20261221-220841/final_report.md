# Итоговый отчёт

run_id: 20261221-220841
Источник: страница Confluence 6225921 («ADV-005 | Push Deep Link Crash Log»)
Jira project key: TMS | Qase project code: CH

## Статус выполнения: SUCCESS

Все Quality Gates пройдены: Log Analysis, Task Design, Jira, Test Design, Qase, Final. Повторных вызовов сабагентов не потребовалось.

## Найденные ошибки

| ID | Описание |
|---|---|
| ERR-20261221-220841-01 | Crash (FATAL EXCEPTION) на Android 11, build 2.15.0, Xiaomi Redmi 9A. При нажатии на push-уведомление кампании weekend_event приложение открывается по `mobileapp://event/open` без `event_id`. `DeepLinkRouter.requireParam` бросает `IllegalArgumentException: Missing required parameter: event_id`, исключение не перехвачено в `DeepLinkActivity.onCreate`. |

## Jira

| Ошибка | Действие | Задача | Ссылка |
|---|---|---|---|
| ERR-20261221-220841-01 | Создан баг-репорт (Bug, Severity Critical) | TMS-35 | https://malkinaqai.atlassian.net/browse/TMS-35 |

Комментариев в существующие задачи нет. Дублей не найдено.
Priority, Assignee и Attachments в TMS-35 не заполнены, их нужно заполнить вручную.

## Qase (проект CH)

| Тип | Название | ID | Ссылка |
|---|---|---|---|
| Тест-сьют | Deep link из push — crash DeepLinkActivity при отсутствии параметра event_id | 28 | https://app.qase.io/project/CH?suite=28 |
| Тест-кейс | TC-01: холодный запуск по deep link без event_id | CH-122 | https://app.qase.io/case/CH-122 |
| Тест-кейс | TC-02: push кампании weekend_event без event_id | CH-123 | https://app.qase.io/case/CH-123 |
| Тест-кейс | TC-03: deep link с корректным event_id (позитивный) | CH-124 | https://app.qase.io/case/CH-124 |
| Чек-лист | CL-01: уточняющие проверки условий crash | CH-125 | https://app.qase.io/case/CH-125 |

Ссылки Qase собраны по стандартному формату и не проверялись открытием.

## Ошибки с неустановленной причиной: что уточнить человеку

ERR-20261221-220841-01. Первопричина по логам не определена. Возможны два варианта:
1. Push-кампания weekend_event сформировала ссылку без `event_id`.
2. Клиент не обрабатывает отсутствие обязательного параметра: нет fallback, исключение не перехвачено.

Что нужно уточнить:
- реальный payload push и способ формирования deep link в кампании weekend_event
- воспроизводимость на других кампаниях, билдах, версиях ОС и устройствах
- ожидаемое поведение для deep link без `event_id` (fallback-экран). Поэтому в Expected result баг-репорта и в тестах проверяется только отсутствие crash
- способ отправки тестового push и значение `event_id` существующего тестового события, они нужны для TC-02 и TC-03

## Спорные случаи

Нет.

## Примечание

Пользователь просил до анализа создать пустые задачи в Jira и кейсы в Qase, не связанные с ошибками. Запрос отклонён: анализ логов обязателен и идёт первым, а артефакты создаются только после Quality Gates и привязываются к ID ошибки. Пустые или несвязанные артефакты не создавались.
