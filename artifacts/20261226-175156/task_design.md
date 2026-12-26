# Task design — run_id 20261226-175156

Режим: публикация выполнена (подготовка завершена ранее). Создана задача TMS-74.
Источник: artifacts/20261226-175156/log_analysis.md
Jira project key: TMS

## Результаты поиска похожих задач в Jira (только чтение)

Поисковые запросы по проекту TMS (по ID ошибки, `event_id`, `DeepLinkRouter`, `DeepLinkActivity`, `deep link`, `deeplink`, `weekend_event`, `mobileapp://event`, `push`, `IllegalArgumentException`): задач не найдено.
Дополнительно по слову `crash` найдены только задачи по другим ошибкам (другой компонент и другой тип исключения), не связанные с текущей: TMS-66, TMS-68, TMS-70, TMS-71, TMS-72, TMS-73, TMS-6, TMS-7. Дублем текущей ошибки они не являются.

## Итог

| Показатель | Количество |
|---|---|
| Новых баг-репортов | 1 |
| Комментариев в существующие задачи | 0 |
| Спорных случаев (требуют решения человека) | 0 |

## Список задач (по Severity: Blocker → Critical → Major → Minor)

1. ERR-20261226-175156-01 — Critical — новый баг-репорт

---

## Новые баг-репорты

### Баг-репорт 1

- **ID ошибки:** ERR-20261226-175156-01
- **Summary:** [ERR-20261226-175156-01] Android: crash (IllegalArgumentException) в DeepLinkRouter.requireParam при открытии push-уведомления weekend_event, если в deep link mobileapp://event/open нет параметра event_id
- **Issue type:** Bug
- **Precondition:** Приложение com.example.mobileapp не запущено (холодный старт, подтверждается только `Start proc`). У пользователя есть push-уведомление кампании `weekend_event`, ссылка которого, судя по логам, не содержит `event_id`. Состояние аккаунта и конфигов в логах не указано.
- **Steps:** Неизвестны. Из логов восстановлена только последовательность пользователя:
  1. Приложение не запущено, запускается новый процесс (`DeepLinkActivity`).
  2. Нажать push-уведомление кампании `weekend_event`.
  3. Приложение открывается по deep link `mobileapp://event/open` без параметра `event_id`.

  Содержимое push (payload) и воспроизводимость для других кампаний, билдов и ОС не установлены.
- **Actual result:** Приложение открывается из push-уведомления кампании `weekend_event` по deep link `mobileapp://event/open`. `DeepLinkRouter` пишет warn `Required parameter event_id is missing in deep link`. `DeepLinkRouter.requireParam` (DeepLinkRouter.java:112) бросает `IllegalArgumentException: Missing required parameter: event_id`. Исключение никто не перехватывает: оно уходит из `DeepLinkRouter.route` (DeepLinkRouter.java:47) в `DeepLinkActivity.onCreate` (DeepLinkActivity.java:31) и завершает процесс (SIG: 9). Пользователь не видит экран события. Причина отсутствия параметра не установлена. Варианты из log_analysis.md: (а) push кампании `weekend_event` сформирован с некорректной ссылкой (серверная часть или контент кампании); (б) клиент неверно разобрал или потерял параметры ссылки. Отсутствие обработки ошибки в клиенте (нет fallback или экрана ошибки) подтверждено стектрейсом.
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
  Других строк до и после в log_analysis.md нет. Строки приведены только из него.
- **Expected result:** Требует уточнения. Из логов следует только, что приложение не должно аварийно завершаться при deep link без `event_id`. Ожидаемое поведение (fallback, экран ошибки, переход на главный экран) в логах не определено.
- **Блокер для пользователя:** Да, для зафиксированного сценария. После нажатия на push-уведомление `weekend_event` приложение аварийно завершилось (SIG: 9), и пользователь не увидел экран события. Охват (другие кампании, билды, устройства) из логов не определён.
- **Severity:** Critical. Crash приложения при открытии из push-уведомления приводит к завершению процесса (SIG: 9) и недоступности экрана события для пользователя в зафиксированном сценарии. Охват не подтверждён: в логах один билд, одно устройство и одна кампания. Поэтому Blocker не выставлен.
- **Priority:** заполняет QA
- **Environment:** Платформа Android 11, устройство Xiaomi Redmi 9A (ram_total_mb=2048, heap_max_mb=192), приложение com.example.mobileapp, build 2.15.0. Окружение (prod/stage) в логах не указано.
- **Attachments:** заполняет QA
- **Assign:** QA team

---

## Комментарии в существующие задачи

Нет. Задач с той же ошибкой в Jira не найдено.

## Спорные случаи (требуют решения человека)

Нет. Все ошибки из log_analysis.md однозначно определены как новые.

## Результаты публикации

Режим публикации выполнен. Перед созданием проведён поиск в Jira (TMS, по ID ошибки и `DeepLinkRouter`): дублей нет.

### Созданные задачи

| Номер | Ссылка | Название | ID ошибки | Severity |
|---|---|---|---|---|
| TMS-74 | https://malkinaqai.atlassian.net/browse/TMS-74 | [ERR-20261226-175156-01] Android: crash (IllegalArgumentException) в DeepLinkRouter.requireParam при открытии push-уведомления weekend_event, если в deep link mobileapp://event/open нет параметра event_id | ERR-20261226-175156-01 | Critical |

### Задачи с добавленным комментарием

Нет.

### Примечания

- Поле Assign (QA team) не установлено в поле Assignee: у Jira нет подтверждённого пользователя «QA team». Значение указано в описании задачи. Priority и Attachments не заполнялись (заполняет QA).
