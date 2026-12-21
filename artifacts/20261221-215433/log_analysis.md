# Анализ логов — run_id 20261221-215433

## Краткое описание логов
- Источник: Confluence, pageId 5013516, страница "EVC-003 | Truncated Crash Log" (версия 1)
- Период: 12-20 16:48:20.011 – 16:48:27.388 (год в логе не указан)
- Приложение: com.example.mobileapp, build 2.15.0, платформа Android 11
- Устройство: Xiaomi Redmi 9A, ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные (user_id, имя, email) заменены метками `<USER_ID>`, `<USER_NAME>`, `<USER_EMAIL>` до анализа
- Лог **обрезан**: последняя строка стека оборвана на `TransactionExecutor.executeCallbacks(Transact`. Блок `Caused by` отсутствует.
- Записей уровня warn: 0. Записей уровня error/crash/exception: 1 цепочка (одна ошибка).

## Список ошибок

### ERR-20261221-215433-01

- **Тип:** crash (FATAL EXCEPTION, `java.lang.RuntimeException`)
- **Шаги пользователя перед ошибкой** (восстановлены по логам):
  1. Запуск приложения (build 2.15.0, Android 11, Xiaomi Redmi 9A).
  2. Сессия пользователя восстановлена автоматически (повторный вход не выполнялся).
  3. Пользователь открывает уровень 14 (`Loading level 14`).
  4. Приложение читает файл сохранения `save_slot_1.dat`.
  5. Происходит запуск `LevelActivity`, приложение аварийно завершается (процесс PID 9530).
- **Место сбоя:** клиент (Android-приложение, падение в главном потоке при запуске `LevelActivity`). Подтверждено только место падения, но не первопричина. Влияние сервера и контента (данные уровня 14, файл сохранения) по логу исключить нельзя.
- **Предполагаемая причина:** не установлена. Лог не содержит корневого исключения, поэтому причина остаётся неизвестной.
  - Подтверждённый факт: при запуске `LevelActivity` в главном потоке возникло `RuntimeException: Unable to start activity`. Это обёртка Android, в которую оно оборачивает исключение из `onCreate`.
  - Предположение (не факт): сбой связан с загрузкой уровня 14 или чтением файла сохранения. Основание: эти записи идут непосредственно перед падением, интервал около 68 мс (16:48:27.320 → 16:48:27.388). Возможна и независимая причина, например нехватка памяти (heap_max_mb=192, ram_total_mb=2048), но в логе нет ни одной строки об `OutOfMemoryError`. Это тоже только гипотеза.
  - Варианты (причина не выбрана, требует уточнения): (а) повреждённый или несовместимый файл сохранения; (б) некорректные данные уровня 14; (в) ошибка инициализации `LevelActivity`; (г) нехватка памяти на устройстве.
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
  12-20 16:48:27.388  9530  9530 E AndroidRuntime: 	at android.app.servertransaction.TransactionExecutor.executeCallbacks(Transact   <-- лог обрезан
  ```
  Наблюдение: чтение сохранения выполняется в потоке 9612, а падение — в главном потоке 9530. В логе нет записи о завершении чтения сохранения (успешного или с ошибкой).
- **Недостающие данные для точного вывода:**
  - полный стектрейс, в том числе блок `Caused by:` с исходным исключением и его место в коде (лог обрезан);
  - результат операции чтения `save_slot_1.dat` (завершилась ли она, ошибка или успех), содержимое и размер файла;
  - логи между 16:48:20.604 и 16:48:27.315 (действия пользователя до выбора уровня; сейчас шаги восстановлены только по 4 записям);
  - данные об использовании памяти в момент падения (признаки OOM, `GC`/`dalvik` записи);
  - воспроизводится ли падение на других устройствах, других уровнях и без сохранения (для различения вариантов а–г);
  - как именно пользователь открыл уровень 14 (кнопка «продолжить», выбор уровня из меню и т. п.).

## Итог
- Найдено ошибок: 1 — ERR-20261221-215433-01 (crash)
- Причина не установлена из-за обрезанного лога; перечислены варианты и недостающие данные.
