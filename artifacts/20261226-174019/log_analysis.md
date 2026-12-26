# Анализ логов — run_id 20261226-174019

## Краткое описание логов
- Источник: Confluence, pageId=5013516, страница «EVC-003 | Truncated Crash Log»
- Период: 12-20 16:48:20.011 — 16:48:27.388 (около 7 секунд)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=11
- Устройство: Xiaomi Redmi 9A, ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные (имя, email, user_id) заменены метками `<USER_NAME>`, `<USER_EMAIL>`, `<USER_ID>` до анализа.
- **Лог обрезан**: последняя строка stack trace оборвана на `TransactionExecutor.executeCallbacks(Transact`. Блок `Caused by:` и остальной stack trace отсутствуют.
- Записей уровня warn нет. Есть одна запись уровня E (crash/exception).

## Сводка
- Найдено ошибок: 1
- ID: ERR-20261226-174019-01

## Ошибки

### ERR-20261226-174019-01
- **Тип:** crash (FATAL EXCEPTION, `java.lang.RuntimeException`)
- **Шаги пользователя перед ошибкой** (восстановлены по логам):
  1. Приложение запущено на Android 11 (Xiaomi Redmi 9A), build 2.15.0.
  2. Сессия пользователя восстановлена автоматически (`AuthManager: User session restored, userId=<USER_ID>`).
  3. Пользователь открыл уровень 14 (`LevelLoader: Loading level 14`).
  4. Фоновый поток (tid 9612) начал читать файл сохранения `save_slot_1.dat` (`SaveManager: Reading save file ...`).
  5. Через ~68 мс после начала чтения сохранения приложение упало при запуске `LevelActivity`.
- **Место сбоя:** клиент (процесс приложения, запуск `com.example.mobileapp.level.LevelActivity`). Подтверждено только то, что сбой произошёл в клиентском процессе. Участие контента (данные уровня 14 или файл сохранения) нельзя ни подтвердить, ни исключить.
- **Предполагаемая причина (ПРЕДПОЛОЖЕНИЕ, не подтверждённый факт):**
  Точная причина не установлена. Исключение `RuntimeException: Unable to start activity` — это обёртка. Реальное исключение находится в отсутствующем блоке `Caused by:`. Возможные варианты, которые лог не позволяет различить:
  - а) ошибка при чтении или разборе файла сохранения `save_slot_1.dat`. Основание: строка `SaveManager: Reading save file` появляется за 68 мс до падения, последняя перед ним запись.
  - б) ошибка при загрузке уровня 14 (`LevelLoader: Loading level 14`), например данные уровня или нехватка памяти. Устройство с 2048 МБ RAM и heap_max_mb=192 — гипотеза, в логе нет записей о нехватке памяти.
  - в) иная ошибка в `onCreate` `LevelActivity`, не связанная с а) и б).

  Причина не установлена, требует уточнения. Один вариант не выбран.
- **Строки логов, подтверждающие вывод:**
  ```
  12-20 16:48:20.011  9530  9530 I MobileApp: user_id=<USER_ID> name="<USER_NAME>" email=<USER_EMAIL> app=com.example.mobileapp build=2.15.0 platform=Android os=11 device="Xiaomi Redmi 9A" ram_total_mb=2048 heap_max_mb=192
  12-20 16:48:20.604  9530  9530 I AuthManager: User session restored, userId=<USER_ID>
  12-20 16:48:27.315  9530  9530 I LevelLoader: Loading level 14
  12-20 16:48:27.320  9530  9612 D SaveManager: Reading save file /data/user/0/com.example.mobileapp/files/save_slot_1.dat
  12-20 16:48:27.388  9530  9530 E AndroidRuntime: FATAL EXCEPTION: main
  12-20 16:48:27.388  9530  9530 E AndroidRuntime: Process: com.example.mobileapp, PID: 9530
  12-20 16:48:27.388  9530  9530 E AndroidRuntime: java.lang.RuntimeException: Unable to start activity ComponentInfo{com.example.mobileapp/com.example.mobileapp.level.LevelActivity}
  12-20 16:48:27.388  9530  9530 E AndroidRuntime: 	at android.app.ActivityThread.performLaunchActivity(ActivityThread.java:3449)
  12-20 16:48:27.388  9530  9530 E AndroidRuntime: 	at android.app.ActivityThread.handleLaunchActivity(ActivityThread.java:3601)
  12-20 16:48:27.388  9530  9530 E AndroidRuntime: 	at android.app.servertransaction.LaunchActivityItem.execute(LaunchActivityItem.java:85)
  12-20 16:48:27.388  9530  9530 E AndroidRuntime: 	at android.app.servertransaction.TransactionExecutor.executeCallbacks(Transact
  ```
- **Недостающие данные для точного вывода:**
  - Полный stack trace, особенно блок `Caused by:` с реальным типом исключения и строкой в коде приложения (лог обрезан).
  - Результат чтения `save_slot_1.dat` (успех или ошибка, размер, формат). После строки `Reading save file` записей `SaveManager` нет.
  - Записи `LevelLoader` после `Loading level 14` (завершилась ли загрузка).
  - Логи памяти (OOM, GC) перед падением.
  - Воспроизводимость: падает ли только на уровне 14, только на этом сохранении или на этом устройстве, и повторяется ли на других устройствах и билдах.
  - Содержимое и состояние файла сохранения (в логах не приведено).
