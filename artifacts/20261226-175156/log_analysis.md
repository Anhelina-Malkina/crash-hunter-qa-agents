# Анализ логов — run_id 20261226-175156

## Краткое описание логов
- Источник: страница Confluence «ADV-005 | Push Deep Link Crash Log» (id 6225921)
- Период: 12-21 08:15:40.310 – 08:15:40.834 (год в логах не указан)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=11
- Устройство: Xiaomi Redmi 9A, ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные (имя, email, user_id) заменены метками до анализа: `<USER_ID>`, `<USER_NAME>`, `<EMAIL>`
- Найдено записей уровня crash/error/exception/warn: 1 warn + 1 crash (FATAL EXCEPTION), объединены в одну ошибку
- Всего ошибок: 1

## Ошибки

### ERR-20261226-175156-01

**Тип:** crash (FATAL EXCEPTION, `java.lang.RuntimeException` → `java.lang.IllegalArgumentException`). Предшествующее предупреждение уровня warn объединено в эту же ошибку как первое звено цепочки.

**Шаги пользователя перед ошибкой** (восстановлено по логам):
1. Приложение com.example.mobileapp не было запущено: запускается новый процесс (`Start proc 7015 ... for activity ...DeepLinkActivity`).
2. Пользователь нажал push-уведомление кампании `weekend_event` (`App opened from push notification, campaign=weekend_event`).
3. Приложение открылось по deep link `mobileapp://event/open` без параметра `event_id`.
4. Приложение аварийно завершилось на экране `DeepLinkActivity`, пользователь не увидел экран события.

**Место сбоя:** клиент (необработанное исключение в `DeepLinkRouter` / `DeepLinkActivity.onCreate`, процесс завершён). Источник отсутствующего параметра не установлен, см. «Предполагаемая причина».

**Цепочка событий (по времени):**
1. 08:15:40.802 — открытие из push (кампания `weekend_event`).
2. 08:15:40.810 — получен deep link `mobileapp://event/open` (без параметров).
3. 08:15:40.814 — warn: параметр `event_id` отсутствует.
4. 08:15:40.821 — FATAL EXCEPTION: `IllegalArgumentException: Missing required parameter: event_id`, брошено в `DeepLinkRouter.requireParam` (DeepLinkRouter.java:112) из `DeepLinkRouter.route` (DeepLinkRouter.java:47) в `DeepLinkActivity.onCreate` (DeepLinkActivity.java:31).
5. 08:15:40.834 — процесс завершён сигналом SIGKILL (`Sending signal. PID: 7015 SIG: 9`).

**Предполагаемая причина (предположение, не подтверждённый факт):**
Deep link из push-уведомления не содержит обязательный параметр `event_id`. Клиент при этом не обрабатывает отсутствие параметра (нет fallback или экрана ошибки), а бросает `IllegalArgumentException` в `onCreate`, что приводит к падению. Логи не позволяют установить, почему параметра нет. Возможные варианты, причина не установлена и требует уточнения:
- (а) push-уведомление кампании `weekend_event` сформировано с некорректной ссылкой (серверная часть или контент кампании);
- (б) клиент неверно разобрал или потерял параметры ссылки.

В любом случае отсутствие обработки ошибки в клиенте подтверждено стектрейсом: `requireParam` бросает исключение, которое никто не перехватывает.

**Строки логов, подтверждающие вывод:**
```
12-21 08:15:40.310  7015  7015 I ActivityManager: Start proc 7015:com.example.mobileapp/u0a198 for activity com.example.mobileapp/.deeplink.DeepLinkActivity
12-21 08:15:40.802  7015  7015 I PushReceiver: App opened from push notification, campaign=weekend_event
12-21 08:15:40.810  7015  7015 D DeepLinkRouter: Handling deep link: mobileapp://event/open
12-21 08:15:40.814  7015  7015 W DeepLinkRouter: Required parameter event_id is missing in deep link
12-21 08:15:40.821  7015  7015 E AndroidRuntime: FATAL EXCEPTION: main
12-21 08:15:40.821  7015  7015 E AndroidRuntime: java.lang.RuntimeException: Unable to start activity ComponentInfo{com.example.mobileapp/com.example.mobileapp.deeplink.DeepLinkActivity}: java.lang.IllegalArgumentException: Missing required parameter: event_id
12-21 08:15:40.821  7015  7015 E AndroidRuntime: Caused by: java.lang.IllegalArgumentException: Missing required parameter: event_id
12-21 08:15:40.821  7015  7015 E AndroidRuntime: \tat com.example.mobileapp.deeplink.DeepLinkRouter.requireParam(DeepLinkRouter.java:112)
12-21 08:15:40.821  7015  7015 E AndroidRuntime: \tat com.example.mobileapp.deeplink.DeepLinkRouter.route(DeepLinkRouter.java:47)
12-21 08:15:40.821  7015  7015 E AndroidRuntime: \tat com.example.mobileapp.deeplink.DeepLinkActivity.onCreate(DeepLinkActivity.java:31)
12-21 08:15:40.834  7015  7015 I Process : Sending signal. PID: 7015 SIG: 9
```

**Недостающие данные для точного вывода:**
- содержимое (payload) push-уведомления кампании `weekend_event`: был ли `event_id` в исходной ссылке;
- кто и как формирует deep link (сервер, контент кампании или клиент);
- состояние приложения до нажатия на push (холодный старт подтверждается только `Start proc`, предыдущие действия не залогированы);
- воспроизводимость: только для кампании `weekend_event` или для любых push с deep link `mobileapp://event/open`, другие версии билда и ОС;
- не залогировано, что видел пользователь на экране до падения.
