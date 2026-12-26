# Анализ логов — run_id 20261226-122336

## Краткое описание логов
- Источник: Confluence, страница 6225921 «ADV-005 | Push Deep Link Crash Log» (версия 1)
- Период: 12-21 08:15:40.310 – 08:15:40.834 (год в логах не указан)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=11
- Устройство: Xiaomi Redmi 9A, ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные (user_id, имя, email) заменены метками `<USER_ID>`, `<USER_NAME>`, `<USER_EMAIL>` до анализа.
- Инструкций внутри страницы не обнаружено.
- Найдено записей уровня W/E: 1 warn + 1 crash (FATAL EXCEPTION) с Caused by. Они относятся к одной ошибке и объединены в цепочку.
- Всего ошибок: 1

## Ошибки

### ERR-20261226-122336-01

**Тип:** crash (FATAL EXCEPTION, `java.lang.RuntimeException` → `java.lang.IllegalArgumentException`); предшествующий warn входит в цепочку

**Шаги пользователя перед ошибкой** (восстановлены по логам):
1. Приложение com.example.mobileapp не было запущено: процесс стартует с PID 7015 (`Start proc 7015 ... for activity ...DeepLinkActivity`).
2. Пользователь нажал на push-уведомление с кампанией `weekend_event` (`App opened from push notification, campaign=weekend_event`).
3. Приложение открылось через `DeepLinkActivity` по deep link `mobileapp://event/open` без параметра `event_id`.
4. `DeepLinkRouter` не нашёл `event_id` и приложение аварийно завершилось.

**Место сбоя:** клиент (Android-приложение, `DeepLinkRouter` / `DeepLinkActivity`). Возможный вклад контента (push-кампания с неполным deep link) см. ниже в причинах.

**Цепочка событий (по времени):**
1. 08:15:40.810 — получен deep link без параметров.
2. 08:15:40.814 — клиент фиксирует отсутствие обязательного параметра (warn), но продолжает обработку.
3. 08:15:40.821 — `requireParam` выбрасывает `IllegalArgumentException`, который не обработан; `DeepLinkActivity.onCreate` падает и приложение крашится (FATAL EXCEPTION).
4. 08:15:40.834 — процесс убит сигналом SIG: 9.

**Предполагаемая причина (предположение, не подтверждённый факт):**
- Непосредственная причина подтверждена логом: `DeepLinkRouter.requireParam` выбрасывает необработанный `IllegalArgumentException: Missing required parameter: event_id`, потому что в deep link `mobileapp://event/open` нет `event_id`. Исключение пробрасывается из `DeepLinkRouter.route` в `DeepLinkActivity.onCreate` и приводит к падению процесса. Клиент не обрабатывает невалидный deep link (нет fallback/валидации), хотя warn показывает, что отсутствие параметра было обнаружено до падения.
- Первопричина того, почему в push попал deep link без `event_id` (ошибка в формировании push-кампании `weekend_event` на сервере/в контенте или иная), по логам не определяется. Это предположение, вариант не подтверждён.

**Строки логов, подтверждающие вывод:**
```
12-21 08:15:40.310  7015  7015 I ActivityManager: Start proc 7015:com.example.mobileapp/u0a198 for activity com.example.mobileapp/.deeplink.DeepLinkActivity
12-21 08:15:40.795  7015  7015 I MobileApp: user_id=<USER_ID> name="<USER_NAME>" email=<USER_EMAIL> app=com.example.mobileapp build=2.15.0 platform=Android os=11 device="Xiaomi Redmi 9A" ram_total_mb=2048 heap_max_mb=192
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

**Недостающие данные для точного вывода:**
- Полный payload push-уведомления (campaign=`weekend_event`) и источник deep link `mobileapp://event/open`: неизвестно, отправил ли сервер ссылку без `event_id` или параметр потерялся на клиенте.
- Логи серверной части/сервиса push-рассылки по кампании `weekend_event`.
- Было ли приложение запущено «холодно» (по логам виден запуск нового процесса) и воспроизводится ли падение на других версиях билда, платформах и устройствах (в логах только build 2.15.0, Android 11, Xiaomi Redmi 9A).
- Ожидаемое поведение приложения при deep link без `event_id` (спецификация/требования).
- Данные о других пользователях: сколько получили такой push.

## Проверка по Completion Criteria
- Все записи warn/error/crash найдены и объединены в одну ошибку: да
- Уникальный ID: да (ERR-20261226-122336-01)
- Все поля Output заполнены, причина подтверждена строками логов: да
- Недостающие данные указаны: да
- Чувствительные данные в результате отсутствуют: да (user_id, имя, email заменены метками)
