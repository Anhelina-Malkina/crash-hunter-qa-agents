# Task design — run_id 20261226-122336

Режим: ПУБЛИКАЦИЯ выполнена (подготовка завершена ранее). Jira project key: TMS.
Источник: artifacts/20261226-122336/log_analysis.md

## Итог
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев (требуют решения человека): 0

## Результаты поиска дублей в Jira (проект TMS, только чтение)
Запросы JQL (text ~):
- `ERR-20261226-122336-01`: 0 результатов
- `event_id`, `DeepLinkRouter`, `DeepLinkActivity`, `deep link`, `weekend_event`: 0 результатов
- `deeplink`, `диплинк`, `mobileapp://`, `уведомлени*`, `PushReceiver`, `Missing required parameter`: задач про deep link или push нет
- `IllegalArgumentException`, `push`, `crash`: найдены только краши по другим функциям. Это не дубли.

Просмотренные задачи с другой функциональностью (не совпадают по месту сбоя, исключению и условию): TMS-41 (Resources$NotFoundException, смена языка), TMS-40 (IndexOutOfBounds, лидерборд), TMS-39 (NPE, DailyRewardActivity), TMS-38 (RuntimeException, LevelActivity), TMS-36 (NPE, ShopActivity), TMS-15 (OOM, WriteReview), TMS-6, TMS-7 (купон), TMS-10, TMS-13, TMS-14, TMS-37.

Вывод: задачи с такой же ошибкой нет, нужен новый баг-репорт.

---

## Баг-репорты (отсортированы по Severity: Blocker → Critical → Major → Minor)

### 1. ERR-20261226-122336-01 — Severity: Critical

- **ID ошибки:** ERR-20261226-122336-01
- **Тип задачи в Jira:** Баг
- **Summary:** [Android 2.15.0] Краш приложения (IllegalArgumentException «Missing required parameter: event_id» в DeepLinkRouter.requireParam) при открытии push-уведомления weekend_event с deep link mobileapp://event/open без event_id [ERR-20261226-122336-01]
- **Precondition:** Приложение com.example.mobileapp (build 2.15.0) не запущено (в логах стартует новый процесс PID 7015 для DeepLinkActivity). Получено push-уведомление кампании `weekend_event`, у которого deep link `mobileapp://event/open` без параметра `event_id`.
- **Steps:**
  1. Убедиться, что приложение не запущено (по логам процесс стартует «с нуля»).
  2. Нажать на push-уведомление кампании `weekend_event` с deep link `mobileapp://event/open` (без `event_id`).
  3. Дождаться открытия `DeepLinkActivity`.

  Примечание: шаги восстановлены по логам. Как получить push без `event_id` (payload, тестовая отправка), неизвестно.
- **Actual result:** `DeepLinkRouter` фиксирует отсутствие `event_id` (W), но продолжает обработку. `DeepLinkRouter.requireParam` выбрасывает необработанный `IllegalArgumentException: Missing required parameter: event_id`. Исключение доходит до `DeepLinkActivity.onCreate`, и приложение падает (FATAL EXCEPTION), процесс убит SIG: 9. Непосредственная причина подтверждена логом: у клиента нет валидации и fallback для deep link без обязательного параметра. Первопричина того, почему в push попал deep link без `event_id`, не установлена. Варианты из log_analysis.md (не подтверждены): ошибка в формировании push-кампании `weekend_event` на сервере или в контенте, либо параметр потерялся на клиенте.
- **Фрагмент лога:**
  ```
  12-21 08:15:40.802  7015  7015 I PushReceiver: App opened from push notification, campaign=weekend_event
  12-21 08:15:40.810  7015  7015 D DeepLinkRouter: Handling deep link: mobileapp://event/open
  12-21 08:15:40.814  7015  7015 W DeepLinkRouter: Required parameter event_id is missing in deep link
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: FATAL EXCEPTION: main
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: Process: com.example.mobileapp, PID: 7015
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: java.lang.RuntimeException: Unable to start activity ComponentInfo{com.example.mobileapp/com.example.mobileapp.deeplink.DeepLinkActivity}: java.lang.IllegalArgumentException: Missing required parameter: event_id
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: Caused by: java.lang.IllegalArgumentException: Missing required parameter: event_id
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: 	at com.example.mobileapp.deeplink.DeepLinkRouter.requireParam(DeepLinkRouter.java:112)
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: 	at com.example.mobileapp.deeplink.DeepLinkRouter.route(DeepLinkRouter.java:47)
  12-21 08:15:40.821  7015  7015 E AndroidRuntime: 	at com.example.mobileapp.deeplink.DeepLinkActivity.onCreate(DeepLinkActivity.java:31)
  12-21 08:15:40.834  7015  7015 I Process : Sending signal. PID: 7015 SIG: 9
  ```
- **Expected result:** Требует уточнения: спецификации поведения при deep link без `event_id` в логах нет. Из логов следует лишь то, что приложение не должно аварийно завершаться при невалидном deep link.
- **Блокер для пользователя:** да, для описанного сценария. Приложение аварийно закрывается при открытии из этого push, и пользователь не попадает в приложение и на экран события по уведомлению. Основание: FATAL EXCEPTION в `DeepLinkActivity.onCreate`, процесс убит. Повторяется ли падение при обычном запуске приложения, неизвестно.
- **Severity:** Critical. Основание: crash при запуске из push-уведомления (FATAL EXCEPTION, процесс убит), пользователь не может открыть приложение через это уведомление, обходной путь по логам неизвестен. Затронут один сценарий (deep link без `event_id`), поэтому это не Blocker. Масштаб (сколько пользователей получили такой push) по логам неизвестен.
- **Priority:** заполняет QA
- **Environment:** Android 11, устройство Xiaomi Redmi 9A (RAM 2048 MB, heap max 192 MB), приложение com.example.mobileapp build 2.15.0. Окружение (prod/stage) в логах не указано. Год в логах не указан (12-21 08:15:40).
- **Attachments:** заполняет QA
- **Assign:** QA team
- **Рекомендуемые labels:** ERR-20261226-122336-01, QA-team, crash-hunter, severity-critical (по аналогии с TMS-40)

**Недостающие данные (из log_analysis.md):** полный payload push `weekend_event` и источник deep link; серверные логи push-рассылки; воспроизводимость на других билдах, платформах и устройствах; спецификация ожидаемого поведения; число затронутых пользователей.

---

## Комментарии в существующие задачи
Нет (задач с такой же ошибкой в Jira не найдено).

## Спорные случаи (требуют решения человека)
Нет. Похожих задач, по которым нельзя однозначно решить, совпадает ли ошибка, не найдено.

## Публикация в Jira
Выполнена в режиме публикации. Перед созданием проверено (JQL по ID ошибки и DeepLinkRouter в TMS): дублей нет. Создание подтверждено Jira (повторное чтение задачи).

### Созданные задачи
| ID ошибки | Действие | Задача Jira | Название | Ссылка |
|---|---|---|---|---|
| ERR-20261226-122336-01 | создана новая задача (Баг, Severity: Critical, labels: ERR-20261226-122336-01, QA-team, crash-hunter, severity-critical) | TMS-42 | [Android 2.15.0] Краш приложения (IllegalArgumentException «Missing required parameter: event_id» в DeepLinkRouter.requireParam) при открытии push-уведомления weekend_event с deep link mobileapp://event/open без event_id [ERR-20261226-122336-01] | https://malkinaqai.atlassian.net/browse/TMS-42 |

### Задачи с добавленным комментарием
Нет.

Примечание: Priority и Attachments оставлены для заполнения QA; Assignee не назначен (в TMS-40 тоже пуст).
