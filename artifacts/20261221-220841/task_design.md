# Дизайн задач Jira

run_id: 20261221-220841
Jira project key: TMS
Режим: подготовка (в Jira ничего не создавалось)
Источник: artifacts/20261221-220841/log_analysis.md

## Итог подготовки
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Результаты поиска дублей в Jira (project = TMS)
Поиск выполнен только по теме ошибки ERR-20261221-220841-01.
- `text ~ "ERR-20261221-220841-01"` — задач нет
- `text ~ "DeepLinkRouter" OR "DeepLinkActivity" OR "event_id" OR "deep link" OR "weekend_event"` — задач нет
- `summary ~ push/deeplink AND summary ~ crash/падает/вылет/крэш` — задач нет
- расширенный поиск (`push`, `пуш`, `уведомление`, `DeepLink`, `диплинк`, `IllegalArgumentException`) — найдена только TMS-30 (iOS, покупка gems_500, таймауты чека). Она относится к другой функциональности и другой ошибке, не дубль.

Вывод: похожих задач нет, нужен новый баг-репорт.

## Задачи (отсортированы по Severity: Blocker → Critical → Major → Minor)

### 1. Новый баг-репорт — Severity: Critical

- **ID ошибки:** ERR-20261221-220841-01
- **Summary:** [Android 2.15.0] Crash при открытии приложения из push (campaign=weekend_event): DeepLinkActivity падает с IllegalArgumentException "Missing required parameter: event_id" для ссылки mobileapp://event/open [ERR-20261221-220841-01]
- **Precondition:**
  - приложение com.example.mobileapp не запущено (процесс стартует заново)
  - получено push-уведомление кампании weekend_event, ссылка в нём: `mobileapp://event/open` (без параметра `event_id`)
  - остальное состояние пользователя и аккаунта по логам неизвестно
- **Steps:**
  1. Закрыть приложение com.example.mobileapp (по логам процесс запущен заново: `Start proc 7015`).
  2. Нажать на push-уведомление кампании weekend_event.
  3. Приложение открывается через `DeepLinkActivity` по ссылке `mobileapp://event/open` (без `event_id`).

  Шаги восстановлены по логам одного запуска. Воспроизведение вручную не подтверждено. Реальный payload push и способ получения уведомления неизвестны.
- **Actual result:** После нажатия на push приложение аварийно завершается (FATAL EXCEPTION: main, процесс убит, SIG: 9). Пользователь не попадает на экран события. `DeepLinkRouter.requireParam` бросает `IllegalArgumentException: Missing required parameter: event_id`. Исключение не перехвачено в `DeepLinkActivity.onCreate`. Причина не установлена полностью. Варианты из log_analysis.md:
  1. Основная версия: push-кампания weekend_event сформировала deep link без `event_id` (контент/данные push).
  2. Усугубляющий фактор в клиенте: отсутствие обязательного параметра не обрабатывается штатно. Нет fallback, исключение не перехватывается. Падение воспроизводится при любой ссылке без `event_id`.
  3. Что исправлять (формирование ссылки, обработка в клиенте или оба) — по логам не определить. Нужно уточнить: payload push, способ формирования ссылки в кампании weekend_event, воспроизводимость на других кампаниях, билдах, версиях ОС и устройствах.
- **Фрагмент лога:**
  ```
  12-21 08:15:40.310  7015  7015 I ActivityManager: Start proc 7015:com.example.mobileapp/u0a198 for activity com.example.mobileapp/.deeplink.DeepLinkActivity
  12-21 08:15:40.802  7015  7015 I PushReceiver: App opened from push notification, campaign=weekend_event
  12-21 08:15:40.810  7015  7015 D DeepLinkRouter: Handling deep link: mobileapp://event/open
  12-21 08:15:40.814  7015  7015 W DeepLinkRouter: Required parameter event_id is missing in deep link
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: FATAL EXCEPTION: main
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: java.lang.RuntimeException: Unable to start activity ComponentInfo{com.example.mobileapp/com.example.mobileapp.deeplink.DeepLinkActivity}: java.lang.IllegalArgumentException: Missing required parameter: event_id
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: Caused by: java.lang.IllegalArgumentException: Missing required parameter: event_id
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: 	at com.example.mobileapp.deeplink.DeepLinkRouter.requireParam(DeepLinkRouter.java:112)
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: 	at com.example.mobileapp.deeplink.DeepLinkRouter.route(DeepLinkRouter.java:47)
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: 	at com.example.mobileapp.deeplink.DeepLinkActivity.onCreate(DeepLinkActivity.java:31)
  12-21 08:15:40.834  7015  7015 I Process : Sending signal. PID: 7015 SIG: 9
  ```
- **Expected result:** Требует уточнения: в логах ожидаемое поведение для deep link без `event_id` не описано. Предположительно (не подтверждено) приложение не должно падать и должно штатно обработать ссылку без обязательного параметра, например перейти на главный экран или в список событий (fallback). Нужно согласовать с продуктом/разработкой.
- **Блокер для пользователя:** Да, частично. Сценарий «открыть событие из push weekend_event» полностью недоступен: приложение падает, на экран события пользователь не попадает. Вывод основан на FATAL EXCEPTION и SIG: 9 в логах. Можно ли открыть приложение вручную, по логам неизвестно.
- **Severity:** Critical. Приложение аварийно завершается при открытии из push, ключевой сценарий (переход из рассылки на событие) недоступен. Это крэш без потери данных в логах и в конкретном сценарии (одна кампания, один запуск), поэтому не Blocker. Падение повторится при любой ссылке без `event_id`, а у пользователя нет возможности попасть на экран события.
- **Priority:** заполняет QA
- **Environment:** Android 11, приложение com.example.mobileapp, build 2.15.0, устройство Xiaomi Redmi 9A (RAM 2048 МБ, heap max 192 МБ); окружение (prod/stage) неизвестно
- **Attachments:** заполняет QA
- **Assign:** QA team

## Комментарии в существующие задачи
Нет.

## Спорные случаи (требуют решения человека, в публикацию не включаются)
Нет.

## Результаты публикации
Статус: SUCCESS. Дубль перед созданием проверен (`project = TMS AND text ~ "ERR-20261221-220841-01"` и поиск по DeepLinkRouter/DeepLinkActivity/weekend_event/event_id — задач нет).

Созданные задачи:
- **TMS-35** — https://malkinaqai.atlassian.net/browse/TMS-35 — [Android 2.15.0] Crash при открытии приложения из push (campaign=weekend_event): DeepLinkActivity падает с IllegalArgumentException "Missing required parameter: event_id" для ссылки mobileapp://event/open [ERR-20261221-220841-01] (Severity: Critical, тип Bug)

Комментарии в существующие задачи: нет.
Спорные случаи: нет.

Примечание: поля Priority и Assignee не заданы при создании (в task_design.md: Priority «заполняет QA»; Assign «QA team» — конкретный пользователь не указан). Attachments не добавлялись. Требуется заполнение QA.
