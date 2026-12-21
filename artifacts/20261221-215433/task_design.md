# Task design — run_id 20261221-215433

Режим: подготовка (в Jira ничего не создавалось). Jira project key: TMS.
Источник: artifacts/20261221-215433/log_analysis.md (найдена 1 ошибка).

## Итог
- Новых баг-репортов: 1 (ERR-20261221-215433-01)
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Поиск похожих задач в Jira (только чтение)
Запросы по проекту TMS: тексты `LevelActivity`, `Unable to start activity`, `save_slot_1`, `level 14`, `FATAL EXCEPTION`, `crash`, `EVC-003`; затем просмотр всего списка задач проекта (16 задач).

Найденные похожие (по теме «краш Android 2.15.0») и вывод по каждой:
| Задача | Название (кратко) | Совпадает? | Основание |
|---|---|---|---|
| TMS-29 | Краш NullPointerException в ShopActivity.renderFeaturedOffer (ERR-20261221-214819-01) | Нет | Другой экран (ShopActivity), другое исключение, другая причина |
| TMS-15 | Краш OutOfMemoryError в PhotoAttachAdapter.loadPreview (ERR-20261215-002146-01) | Нет | Другой экран (WriteReview), в текущем логе нет OutOfMemoryError; OOM — лишь одна из гипотез |
| TMS-13 | Корзина пуста после process_death | Нет | Другая функциональность |

Задач про `LevelActivity`, загрузку уровня 14 или чтение `save_slot_1.dat` нет → дубля нет, нужен новый баг-репорт.

## Баг-репорты (отсортированы по Severity)

### 1. [Critical] Новый баг-репорт — ERR-20261221-215433-01

- **ID ошибки:** ERR-20261221-215433-01
- **Summary:** [Android 2.15.0] Краш приложения (RuntimeException: Unable to start activity LevelActivity) при открытии уровня 14 сразу после чтения save_slot_1.dat; причина не установлена, лог обрезан [ERR-20261221-215433-01]
- **Precondition:** Пользователь авторизован (сессия восстановлена автоматически, без повторного входа). Существует файл сохранения `save_slot_1.dat`. Состояние файла (размер, содержимое) неизвестно.
- **Steps:** неизвестны. По логам восстановлено только:
  1. Запустить приложение (build 2.15.0, Android 11, Xiaomi Redmi 9A); сессия пользователя восстанавливается автоматически.
  2. Открыть уровень 14 (`Loading level 14`). Каким способом пользователь открыл уровень («продолжить», выбор из меню и т. п.), неизвестно.
  3. Приложение читает `save_slot_1.dat` и запускает `LevelActivity` → краш.
  Действия пользователя между 16:48:20.604 и 16:48:27.315 в логе отсутствуют. Воспроизводимость не проверена.
- **Actual result:** Приложение аварийно завершается (FATAL EXCEPTION в главном потоке, PID 9530): `java.lang.RuntimeException: Unable to start activity ComponentInfo{com.example.mobileapp/com.example.mobileapp.level.LevelActivity}`. **Причина не установлена:** лог обрезан на `TransactionExecutor.executeCallbacks(Transact`, блока `Caused by` нет, корневое исключение неизвестно. В логе также нет записи о завершении чтения `save_slot_1.dat`. Требуется уточнить причину по полному стектрейсу. Варианты из анализа (не подтверждены): (а) повреждённый или несовместимый файл сохранения; (б) некорректные данные уровня 14; (в) ошибка инициализации `LevelActivity`; (г) нехватка памяти (heap_max_mb=192, ram_total_mb=2048; строк об `OutOfMemoryError` в логе нет). Влияние сервера и контента исключить нельзя.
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
  12-20 16:48:27.388  9530  9530 E AndroidRuntime: 	at android.app.servertransaction.TransactionExecutor.executeCallbacks(Transact   <-- лог обрезан
  ```
  (идентификаторы пользователя в логе заменены метками; строка с персональными данными устройства/пользователя не приведена)
- **Expected result:** Уровень 14 открывается, приложение не завершается аварийно. Поведение при невозможности прочитать сохранение или загрузить уровень — требует уточнения.
- **Блокер для пользователя:** не известно. Падение произошло при открытии уровня 14, но по одному логу неизвестно, повторяется ли оно при повторном запуске и возможно ли пройти уровень в обход (другой слот, другое устройство).
- **Severity:** Critical. Обоснование: приложение аварийно завершается при открытии игрового уровня, пользователь теряет текущую сессию и, возможно, не может продолжить игру с уровня 14. Blocker не присвоен, так как воспроизводимость и невозможность обхода не подтверждены; Major не подходит из-за краша основного игрового сценария.
- **Priority:** заполняет QA
- **Environment:** Android 11, Xiaomi Redmi 9A (RAM 2048 MB, heap max 192 MB), приложение com.example.mobileapp build 2.15.0; окружение (prod/stage) — не указано в логе. Источник: Confluence, страница «EVC-003 | Truncated Crash Log» (pageId 5013516).
- **Attachments:** заполняет QA
- **Assign:** QA team
- **Недостающие данные (для уточнения причины):** полный стектрейс с `Caused by:`; результат чтения `save_slot_1.dat` (размер, содержимое, успех/ошибка); логи между 16:48:20.604 и 16:48:27.315; данные о памяти (GC/dalvik) в момент падения; воспроизводимость на других устройствах, уровнях и без сохранения; способ открытия уровня 14.

## Комментарии в существующие задачи
Нет.

## Спорные случаи (требуют решения человека)
Нет. Неустановленная причина ошибки не является спорным случаем; баг-репорт подготовлен с пометкой о необходимости уточнить причину.

## Результат публикации
Публикация выполнена (режим публикации). Перед созданием проведён поиск в TMS по `ERR-20261221-215433-01` и `LevelActivity` — дублей нет.

### Созданные задачи
| Номер | Ссылка | Название | Severity |
|---|---|---|---|
| TMS-31 | https://malkinaqai.atlassian.net/browse/TMS-31 | [Android 2.15.0] Краш приложения (RuntimeException: Unable to start activity LevelActivity) при открытии уровня 14 сразу после чтения save_slot_1.dat; причина не установлена, лог обрезан [ERR-20261221-215433-01] | Critical |

### Комментарии в существующие задачи
Нет.

### Примечания
- Тип задачи: Bug. Severity, Precondition, Steps, Actual/Expected result, Environment и др. внесены в description.
- Поля Priority и Attachments не заполнялись (по шаблону заполняет QA). Assignee не назначался: «QA team» — не конкретный пользователь, значение указано в description (Assign: QA team).
- Спорные случаи не публиковались (их нет).
