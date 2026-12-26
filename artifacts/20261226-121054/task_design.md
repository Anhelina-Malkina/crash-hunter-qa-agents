# Task design — run_id 20261226-121054

Режим: подготовка (в Jira ничего не создавалось)
Источник: artifacts/20261226-121054/log_analysis.md
Jira project key: TMS

## Результаты поиска похожих задач в Jira

Поиск выполнен только по текущей ошибке ERR-20261226-121054-01 (JQL по проекту TMS: ID ошибки; `LevelActivity`, `Unable to start activity`, `save_slot_1`, `FATAL EXCEPTION`; `level 14`/`уровень 14`/`crash`/`краш`/`падение`).

- По ID ошибки ERR-20261226-121054-01: задач нет.
- По `LevelActivity`, `save_slot_1`, `level 14`, `LevelLoader`, `SaveManager`: задач нет.
- Просмотрены задачи, найденные по общим словам «crash/краш/FATAL EXCEPTION». Это другие ошибки, не совпадают с текущей:
  - TMS-36: NullPointerException в `ShopActivity.renderFeaturedOffer` (магазин, пустой кэш), другой компонент и другое исключение
  - TMS-15: OutOfMemoryError в `PhotoAttachAdapter.loadPreview` (WriteReview, фото 4000x3000), другой экран и другой сценарий
  - TMS-6: NullReferenceException в `BonusPopup.ShowCoupon`, билд 2.14.0, другой сценарий
  - TMS-7, TMS-13: не краши, другие сценарии (Wallet, корзина)
- Вывод: дубль не найден, нужен новый баг-репорт. Однозначность определения не нарушена, спорных случаев нет.

## Сводка

| Показатель | Значение |
|---|---|
| Ошибок в log_analysis.md | 1 |
| Новых баг-репортов | 1 |
| Комментариев в существующие задачи | 0 |
| Спорных случаев | 0 |

Порядок по Severity: Critical (ERR-20261226-121054-01).

---

## Новые баг-репорты

### Баг-репорт 1 — ERR-20261226-121054-01

- **ID ошибки:** ERR-20261226-121054-01
- **Summary:** [Android 2.15.0] Краш приложения (RuntimeException «Unable to start activity LevelActivity») при запуске уровня 14 сразу после чтения save_slot_1.dat; причина не установлена, лог обрезан [ERR-20261226-121054-01]
- **Precondition:**
  - Android 11, Xiaomi Redmi 9A (ram_total_mb=2048, heap_max_mb=192), приложение com.example.mobileapp build 2.15.0
  - Пользователь авторизован, сессия восстановлена автоматически (`AuthManager: User session restored`)
  - Используется слот сохранения `save_slot_1.dat`; его состояние, размер и версия формата неизвестны
- **Steps:** Неизвестны. По логу видна последовательность: запуск приложения → автоматическое восстановление сессии → загрузка уровня 14 (`Loading level 14`) → чтение `save_slot_1.dat` → падение при запуске `LevelActivity`. Как пользователь инициировал загрузку уровня 14, лог не показывает. Воспроизведение не проверялось.
- **Actual result:** При запуске уровня 14 приложение завершается аварийно: в главном потоке возникает `java.lang.RuntimeException: Unable to start activity ComponentInfo{com.example.mobileapp/com.example.mobileapp.level.LevelActivity}` (FATAL EXCEPTION, PID 9530), через ~68 мс после начала чтения `save_slot_1.dat`. **Причина не установлена:** лог обрезан на `TransactionExecutor.executeCallbacks(Transact`, блок `Caused by:` отсутствует, виден только фреймворк Android. Варианты из анализа (ни один не подтверждён):
  - A: исключение при инициализации `LevelActivity` при загрузке уровня 14 (контент уровня повреждён или несовместим)
  - B: ошибка чтения или разбора файла сохранения `save_slot_1.dat` (файл повреждён или несовместимого формата)
  - C: нехватка памяти на устройстве с малым объёмом ресурсов (прямых признаков `OutOfMemoryError` в логе нет, самый слабо подтверждённый вариант)

  Требует уточнения: полный стек-трейс с блоком `Caused by:` и строками классов `com.example.mobileapp.*`, результат чтения `save_slot_1.dat`, логи памяти (OOM, lowmemorykiller, GC), воспроизводимость на других уровнях, слотах, устройствах и билдах, была ли миграция формата сохранения при обновлении до 2.15.0, действие пользователя, запустившее загрузку уровня.
- **Фрагмент лога:**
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
  Примечания: лог обрывается на последней строке, строк после неё нет; строки до падения взяты из log_analysis.md (между `Loading level 14` и `FATAL EXCEPTION` других строк в анализе нет). Данные пользователя в логе заменены метками.
- **Expected result:** Требует уточнения. Из лога следует только, что приложение не должно аварийно завершаться при запуске уровня; ожидаемое поведение при проблемном уровне или сохранении (загрузка, сообщение об ошибке, сброс слота) из лога не следует.
- **Блокер для пользователя:** Да, для запуска уровня 14 в описанном состоянии: приложение аварийно завершается, пользователь не может пройти этот уровень. Основание: FATAL EXCEPTION при запуске `LevelActivity`. Влияние на другие уровни и наличие обходного пути неизвестны, в логе один случай.
- **Severity:** Critical. Краш приложения при запуске уровня в основном игровом сценарии: пользователь теряет текущую сессию и не может продолжить игру на этом уровне. Не Blocker: воспроизводимость и охват (другие уровни, слоты, устройства, пользователи) не подтверждены, в логе один случай; потери данных по логу не показано.
- **Priority:** заполняет QA
- **Environment:** Android 11, Xiaomi Redmi 9A (ram_total_mb=2048, heap_max_mb=192), com.example.mobileapp build 2.15.0; окружение (prod/stage) не указано; год и часовой пояс записей не указаны. Источник: Confluence «EVC-003 | Truncated Crash Log» (pageId 5013516, версия 1)
- **Attachments:** заполняет QA
- **Assign:** QA team

---

## Комментарии в существующие задачи

Нет.

## Спорные случаи (требуют решения человека)

Нет. Неустановленная причина ошибки спорным случаем не является, по ней подготовлен баг-репорт.

## Результаты публикации

Публикация выполнена (режим публикации). Проверка идемпотентности перед созданием: поиск в TMS по `ERR-20261226-121054-01` и по `LevelActivity` в summary — задач нет.

### Созданные задачи

| Номер | Ссылка | Название | ID ошибки | Severity |
|---|---|---|---|---|
| TMS-38 | https://malkinaqai.atlassian.net/browse/TMS-38 | [Android 2.15.0] Краш приложения (RuntimeException «Unable to start activity LevelActivity») при запуске уровня 14 сразу после чтения save_slot_1.dat; причина не установлена, лог обрезан [ERR-20261226-121054-01] | ERR-20261226-121054-01 | Critical |

Issue type: Bug; статус: «К выполнению»; labels: `ERR-20261226-121054-01`, `severity-critical`. Jira подтвердила создание (id 10037).

Примечание: поле Assignee не заполнено — пользователь «QA team» в Jira не определён; значение «QA team» указано в описании задачи. Priority и Attachments не заполнялись (заполняет QA).

### Задачи с добавленным комментарием

Нет (комментарии не планировались).

### Спорные случаи

Нет, ничего не пропущено.
