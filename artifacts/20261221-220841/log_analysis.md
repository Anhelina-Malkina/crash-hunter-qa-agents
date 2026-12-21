# Анализ логов

run_id: 20261221-220841

## Краткое описание логов
- Источник: страница Confluence 6225921 «ADV-005 | Push Deep Link Crash Log»
- Период: 12-21 08:15:40.310 – 08:15:40.834 (один запуск, менее 1 секунды)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=11
- Устройство: Xiaomi Redmi 9A (ram_total_mb=2048, heap_max_mb=192)
- Чувствительные данные (user_id, имя, email) заменены метками `<USER_ID>`, `<USER_NAME>`, `<USER_EMAIL>` до анализа
- Найдено записей уровня warn/error/crash/exception: 1 W + 12 E, объединены в 1 ошибку (цепочка warn → crash)

## Ошибки

### ERR-20261221-220841-01

- **Тип:** crash (FATAL EXCEPTION, `java.lang.RuntimeException` / `IllegalArgumentException`); предшествующее предупреждение — warn

- **Шаги пользователя перед ошибкой** (восстановлены по логам):
  1. Приложение com.example.mobileapp не было запущено (процесс стартует заново: `Start proc 7015`).
  2. Пользователь нажал на push-уведомление (campaign=weekend_event).
  3. Приложение открылось через `DeepLinkActivity` по ссылке `mobileapp://event/open` — без параметра `event_id`.
  4. Приложение аварийно завершилось, пользователь на экран события не попал.

- **Место сбоя:** клиент (Android-приложение, `DeepLinkRouter` / `DeepLinkActivity`). Ссылка deep link приходит из push-кампании, поэтому возможный вклад контента/сервера push-рассылки см. ниже.

- **Цепочка событий (в порядке времени):**
  1. Запуск процесса для `DeepLinkActivity`.
  2. Приложение открыто из push (campaign=weekend_event).
  3. `DeepLinkRouter` обрабатывает ссылку `mobileapp://event/open`.
  4. warn: обязательный параметр `event_id` отсутствует в ссылке.
  5. `DeepLinkRouter.requireParam` бросает `IllegalArgumentException`, исключение не обработано в `DeepLinkActivity.onCreate`.
  6. FATAL EXCEPTION: main, процесс убит (SIG: 9).

- **Предполагаемая причина (предположение, не подтверждённый факт):**
  1. Основная версия: в push-кампании weekend_event deep link сформирован без параметра `event_id` (`mobileapp://event/open`). Это — первопричина (контент/данные push).
  2. Усугубляющий фактор в клиенте: отсутствие обязательного параметра не обрабатывается штатно. Вместо fallback (например, переход на главный экран или список событий) `DeepLinkRouter.requireParam` бросает исключение в `DeepLinkActivity.onCreate`, которое никто не перехватывает, и приложение падает.
  3. Какой именно из факторов нужно исправлять (формирование ссылки, обработка в клиенте или оба), по логам не определить. Падение клиента воспроизводится при любой ссылке без `event_id`, независимо от того, почему она такая.

- **Строки логов, подтверждающие вывод:**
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
  - Что подтверждают: warn в 08:15:40.814 и исключение с тем же текстом в 08:15:40.821 показывают, что ссылка пришла без `event_id`; стек (`requireParam` → `route` → `onCreate`) показывает, что исключение не перехвачено; `PushReceiver` показывает источник ссылки — push-кампанию weekend_event.

- **Недостающие данные для точного вывода:**
  - Реальное содержимое push-уведомления (payload) и способ формирования deep link в кампании weekend_event: логи не показывают, пропущен `event_id` на стороне рассылки или потерян при передаче/разборе.
  - Был ли воспроизведён сбой при других кампаниях и других ссылках без `event_id`.
  - Был ли воспроизведён сбой на других версиях билда, версиях ОС и устройствах (в логах только build 2.15.0, Android 11, Xiaomi Redmi 9A).
  - Логи одного запуска, в состоянии приложения до нажатия на push нет (было ли приложение закрыто или в фоне — по строке `Start proc` его закрыли, но состояние экрана до этого неизвестно).
  - Ожидаемое поведение (требование) для deep link без `event_id`: в логах его нет.
