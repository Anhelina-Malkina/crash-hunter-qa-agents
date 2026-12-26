# Task design — run_id 20261226-174019

Режим: подготовка (в Jira ничего не создавалось). Jira project key: TMS.
Источник: artifacts/20261226-174019/log_analysis.md

## Сводка
- Ошибок в log_analysis.md: 1 (ERR-20261226-174019-01)
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев (не публикуются): 0

## Результаты поиска дублей в Jira (только поиск)
Поиск по проекту TMS: по ID ошибки `ERR-20261226-174019-01`, по `LevelActivity`, `save_slot_1`, `Unable to start activity`, `LevelLoader`, `SaveManager`, `RuntimeException`, `FATAL EXCEPTION`, `level 14`, по summary («уровень», «сохранени»), а также по всем Bug со словом crash.
- Задач с той же ошибкой не найдено.
- Найдены другие crash, они не совпадают по типу исключения, компоненту и сценарию, поэтому дублями не считаются:
  - TMS-68: NullPointerException в `ShopActivity.renderFeaturedOffer` (магазин, пустой кэш).
  - TMS-66: OutOfMemoryError в `PhotoAttachAdapter.loadPreview` (WriteReview, выбор фото).
- Связанные по смыслу задачи (для информации, не дубли): TMS-66 — тот же билд 2.15.0 и то же устройство Xiaomi Redmi 9A. Один из вариантов причины текущей ошибки (нехватка памяти) гипотеза, в логе не подтверждена. Связь не установлена.

## Баг-репорты (отсортированы по Severity: Blocker → Critical → Major → Minor)

### 1. [Critical] ERR-20261226-174019-01

- **ID ошибки:** ERR-20261226-174019-01
- **Issue type:** Bug
- **Summary:** [ERR-20261226-174019-01] Android: crash (RuntimeException "Unable to start activity") при запуске LevelActivity после открытия уровня 14 и начала чтения save_slot_1.dat; причина не установлена (лог обрезан)
- **Precondition:** Приложение запущено, сессия пользователя восстановлена автоматически (`AuthManager: User session restored`). Состояние файла сохранения `save_slot_1.dat` и данных уровня 14 неизвестно: в логах не приведено.
- **Steps:** Неизвестны. Из логов восстановлена только последовательность:
  1. Запустить приложение на Android 11 (Xiaomi Redmi 9A), build 2.15.0.
  2. Сессия пользователя восстанавливается автоматически.
  3. Открыть уровень 14 (`LevelLoader: Loading level 14`).
  4. Фоновый поток (tid 9612) начинает читать `save_slot_1.dat` (`SaveManager: Reading save file`).
  5. Через ~68 мс приложение падает при запуске `LevelActivity`.

  Воспроизводимость (только уровень 14, только это сохранение, только это устройство или билд) не установлена.
- **Actual result:** При открытии уровня 14 приложение аварийно завершается: `FATAL EXCEPTION: main`, `java.lang.RuntimeException: Unable to start activity ComponentInfo{com.example.mobileapp/com.example.mobileapp.level.LevelActivity}`. Причина не установлена: это исключение-обёртка, реальное исключение находится в блоке `Caused by:`, а лог обрезан на `TransactionExecutor.executeCallbacks(Transact`. Варианты из log_analysis.md, которые лог не позволяет различить: а) ошибка при чтении или разборе `save_slot_1.dat` (последняя запись перед падением, за 68 мс); б) ошибка при загрузке уровня 14 (данные уровня или нехватка памяти; ram_total_mb=2048, heap_max_mb=192, записей о нехватке памяти в логе нет); в) иная ошибка в `onCreate` `LevelActivity`. Подтверждено только, что сбой произошёл в клиентском процессе. **Необходимо уточнение:** полный stack trace с `Caused by:`, результат чтения `save_slot_1.dat`, записи `LevelLoader` после `Loading level 14`, логи памяти (OOM/GC), воспроизводимость на других уровнях, устройствах и билдах.
- **Фрагмент лога:**
  ```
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
  Лог обрезан, строк после последней нет. Строки приведены только из log_analysis.md.
- **Expected result:** Требует уточнения. Из логов следует только, что приложение не должно аварийно завершаться при открытии уровня 14. Ожидаемое поведение при некорректном или недоступном файле сохранения или данных уровня в логах не определено.
- **Блокер для пользователя:** Да, для зафиксированного сценария. Приложение аварийно завершилось при запуске `LevelActivity`, поэтому пользователь не смог открыть уровень 14. Охват (другие уровни, устройства, билды) из логов не определён.
- **Severity:** Critical. Crash приложения при открытии уровня приводит к аварийному завершению процесса (FATAL EXCEPTION) и недоступности уровня 14 для пользователя в зафиксированном сценарии. Охват не подтверждён: в логах один билд, одно устройство и один уровень. Поэтому Blocker не выставлен. Оценку можно пересмотреть после выяснения причины и охвата.
- **Priority:** заполняет QA
- **Environment:** Android 11, устройство Xiaomi Redmi 9A (ram_total_mb=2048, heap_max_mb=192), приложение com.example.mobileapp, build 2.15.0. Окружение (prod/stage) в логах не указано.
- **Attachments:** заполняет QA
- **Assign:** QA team

## Комментарии в существующие задачи
Нет.

## Спорные случаи (требуют решения человека, не публикуются)
Нет. Неустановленная причина ошибки спорным случаем не является: баг-репорт подготовлен, необходимость уточнения указана в Actual result.

## Публикация в Jira
Выполнена в режиме публикации. Перед созданием повторно проверено отсутствие дубля по ID ошибки (задач не найдено). Создание подтверждено Jira (запрос getJiraIssue и поиск по ID ошибки возвращают задачу).

### Созданные задачи
| ID ошибки | Номер | Ссылка | Название |
|---|---|---|---|
| ERR-20261226-174019-01 | TMS-70 | https://malkinaqai.atlassian.net/browse/TMS-70 | [ERR-20261226-174019-01] Android: crash (RuntimeException "Unable to start activity") при запуске LevelActivity после открытия уровня 14 и начала чтения save_slot_1.dat; причина не установлена (лог обрезан) |

Статус задачи: «К выполнению». Поле Assign (QA team) указано в описании, исполнитель в Jira не назначался. Priority и Attachments заполняет QA.

### Задачи с добавленным комментарием
Нет.
