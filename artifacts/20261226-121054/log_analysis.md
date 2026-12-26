# Анализ логов — run_id 20261226-121054

## Краткое описание логов
- Источник: Confluence, pageId=5013516, страница "EVC-003 | Truncated Crash Log" (версия 1)
- Период: 12-20 16:48:20.011 – 16:48:27.388 (год в логе не указан, часовой пояс не указан)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=11
- Устройство: Xiaomi Redmi 9A, ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные (имя, email, user_id) заменены метками: `<USER_NAME>`, `<USER_EMAIL>`, `<USER_ID>`
- Всего записей уровня crash/error/exception/warn: 1 группа (FATAL EXCEPTION, 5 строк `E AndroidRuntime` с одним timestamp, объединены в одну ошибку)
- **Важно:** лог обрезан. Последняя строка стека оборвана на `TransactionExecutor.executeCallbacks(Transact`. Блок `Caused by:` отсутствует.

## Найденные ошибки

### ERR-20261226-121054-01

- **Тип:** crash (FATAL EXCEPTION, `java.lang.RuntimeException`)
- **Шаги пользователя перед ошибкой** (восстановлены только по логу):
  1. Запуск приложения (`I MobileApp:` build=2.15.0, Android 11, Xiaomi Redmi 9A) — 16:48:20.011
  2. Сессия пользователя восстановлена автоматически (`AuthManager: User session restored`) — 16:48:20.604
  3. Пользователь запускает уровень 14 (`LevelLoader: Loading level 14`) — 16:48:27.315
  4. Приложение читает файл сохранения `save_slot_1.dat` (`SaveManager: Reading save file ...`) — 16:48:27.320
  5. Запуск `LevelActivity` завершается падением — 16:48:27.388 (через ~68 мс после начала чтения сохранения)
  - Лог не показывает, как именно пользователь инициировал загрузку уровня (нажатие кнопки, продолжение игры и т.п.).
- **Место сбоя:** не установлено. Падение происходит на клиенте, в процессе приложения (PID 9530), при запуске `LevelActivity`. Что именно вызвало падение — код клиента или данные (контент уровня 14 / файл сохранения) — по логу определить нельзя. Сервер в логе не участвует.
- **Предполагаемая причина (предположение, не подтверждённый факт):** причина не установлена, требует уточнения. По имеющимся строкам возможны варианты, ни один не подтверждён:
  - Вариант A: исключение при инициализации `LevelActivity` во время загрузки уровня 14. Контент уровня 14 повреждён или несовместим. Основание: `Loading level 14` непосредственно перед падением и `Unable to start activity ... LevelActivity`.
  - Вариант B: ошибка чтения или разбора файла сохранения `save_slot_1.dat`. Файл повреждён или имеет несовместимый формат. Основание: `Reading save file ...save_slot_1.dat` — последняя запись перед падением, интервал 68 мс.
  - Вариант C: нехватка памяти на устройстве с малым объёмом ресурсов. Основание: `ram_total_mb=2048 heap_max_mb=192`. Прямых признаков `OutOfMemoryError` в лог не попало, это самый слабо подтверждённый вариант.
  - `RuntimeException` в `performLaunchActivity` — обёртка. Первопричина должна быть в блоке `Caused by:`, которого в обрезанном логе нет.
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
  Замечание: `SaveManager` пишет в потоке 9612, падение происходит в главном потоке 9530. По логу нельзя определить, завершилось ли чтение файла к моменту падения.
- **Недостающие данные для точного вывода:**
  - Полный стек-трейс: оставшиеся строки и, главное, блок `Caused by:` с типом исключения и сообщением (лог обрезан на `TransactionExecutor.executeCallbacks(Transact`)
  - Строки стека с классами приложения (`com.example.mobileapp.*`) с номерами строк: в видимой части только фреймворк Android
  - Результат чтения `save_slot_1.dat` (успех, ошибка, размер, содержимое/версия формата), логов после 16:48:27.320 из `SaveManager` и `LevelLoader` нет
  - Логи памяти (`OutOfMemoryError`, `lowmemorykiller`, GC) перед падением
  - Воспроизводится ли падение на других уровнях, другом слоте сохранения, других устройствах и билдах
  - Версия формата сохранения и была ли миграция при обновлении до 2.15.0
  - Действие пользователя, которое инициировало загрузку уровня 14
  - Год и часовой пояс записей

## Сводка
- Найдено ошибок: 1 (ERR-20261226-121054-01)
- Причина не установлена, лог обрезан. Ошибка подтверждена логом (crash), баг-репорт по ней заводится с указанием недостающих данных.
