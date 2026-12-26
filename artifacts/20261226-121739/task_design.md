# Дизайн задач Jira — run_id 20261226-121739

Режим: подготовка выполнен, затем публикация (см. раздел «Публикация в Jira»). Jira project key: TMS.
Источник: artifacts/20261226-121739/log_analysis.md

## Итог
- Ошибок в log_analysis.md: 1
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Поиск дублей в Jira (только чтение)
Выполнены JQL-запросы по проекту TMS:
- `text ~ "IndexOutOfBoundsException"` → 0 задач
- `text ~ "leaderboard" OR "LeaderboardAdapter" OR "highlightTopPlayer"` → 0 задач
- `text ~ "ERR-20261226-121739-01"` → 0 задач
- `text ~ "лидерборд" OR "рейтинг" OR "crash" OR "IndexOutOfBounds"` → 5 задач, не связанных с лидербордом (TMS-38 LevelActivity RuntimeException, TMS-36 ShopActivity NPE, TMS-15 PhotoAttachAdapter OOM, TMS-7 купон Wallet, TMS-6 BonusPopup NPE)
- общий просмотр проекта (20 последних задач) → задач по лидерборду / IndexOutOfBoundsException нет

Вывод: похожих задач нет, дубль невозможен → нужен новый баг-репорт.

## Баг-репорты (отсортированы по Severity: Blocker → Critical → Major → Minor)

### 1. Severity: Critical — ERR-20261226-121739-01

- **ID ошибки:** ERR-20261226-121739-01

- **Summary:** [Android 2.15.0] Краш приложения (IndexOutOfBoundsException в LeaderboardAdapter.highlightTopPlayer) при открытии лидерборда на вкладке weekly, если список пуст (entries=0) [ERR-20261226-121739-01]

- **Precondition:** Пользователь авторизован (сессия восстановлена при запуске). Лидерборд за период weekly возвращает 0 записей. Причина пустого лидерборда по логам не определена.

- **Steps:** неизвестны как минимальные шаги воспроизведения. Последовательность из лога перед сбоем:
  1. Запустить приложение (MainActivity), сессия пользователя восстановлена
  2. Дождаться загрузки главного меню
  3. Открыть форму обратной связи и отправить отзыв (HTTP 200)
  4. Вернуться в главное меню (загружено повторно)
  5. Открыть экран лидерборда, вкладка `weekly`
  6. Лидерборд загружен с `entries=0` → приложение падает

  Влияние шагов 3–4 (отправка отзыва) на сбой по логам не установлено.

- **Actual result:** Приложение аварийно завершается (FATAL EXCEPTION, процесс убит SIG: 9) сразу после загрузки пустого лидерборда: `java.lang.IndexOutOfBoundsException: Index: 0, Size: 0` в `LeaderboardAdapter.highlightTopPlayer(LeaderboardAdapter.java:88)`, вызов из `LeaderboardActivity.onLeaderboardLoaded(LeaderboardActivity.java:73)`. Запрос к серверу завершился без ошибки, клиент не обработал пустой список.
  Вероятная причина (предположение, не подтверждённый факт): `highlightTopPlayer` обращается к элементу с индексом 0 без проверки на пустой список. Первопричина пустого списка (нет данных за неделю или ошибочный пустой ответ сервера) по логам не установлена; тело ответа сервера и исходный код в логах отсутствуют.

- **Фрагмент лога:**
  ```
  12-21 16:20:52.118  9127  9127 I LeaderboardActivity: Opening leaderboard, tab=weekly
  12-21 16:20:52.131  9127  9204 D LeaderboardRepository: Requesting leaderboard, period=weekly
  12-21 16:20:52.640  9127  9204 I LeaderboardRepository: Leaderboard loaded, entries=0
  12-21 16:20:52.648  9127  9127 D LeaderboardAdapter: Highlighting top player, position=0
  12-21 16:20:52.655  9127  9127 E AndroidRuntime: FATAL EXCEPTION: main
  12-21 16:20:52.655  9127  9127 E AndroidRuntime: Process: com.example.mobileapp, PID: 9127
  12-21 16:20:52.655  9127  9127 E AndroidRuntime: java.lang.IndexOutOfBoundsException: Index: 0, Size: 0
  12-21 16:20:52.655  9127  9127 E AndroidRuntime: 	at java.util.ArrayList.get(ArrayList.java:437)
  12-21 16:20:52.655  9127  9127 E AndroidRuntime: 	at com.example.mobileapp.leaderboard.LeaderboardAdapter.highlightTopPlayer(LeaderboardAdapter.java:88)
  12-21 16:20:52.655  9127  9127 E AndroidRuntime: 	at com.example.mobileapp.leaderboard.LeaderboardActivity.onLeaderboardLoaded(LeaderboardActivity.java:73)
  12-21 16:20:52.668  9127  9127 I Process : Sending signal. PID: 9127 SIG: 9
  ```
  (Строк после сбоя в log_analysis.md нет, кроме завершения процесса; состав фрагмента ограничен данными анализа.)

- **Expected result:** требует уточнения (в логах нет требований к поведению экрана при пустом лидерборде; очевидно лишь, что приложение не должно аварийно завершаться — это вывод, а не данные из логов).

- **Блокер для пользователя:** да — для сценария «открыть лидерборд с пустым списком»: приложение аварийно завершается и пользователь не может просмотреть экран лидерборда (основано на FATAL EXCEPTION и SIG: 9). Воспроизводимость на других вкладках/при непустом списке не известна.

- **Severity:** Critical — крэш приложения с потерей текущей сессии пользователя при открытии лидерборда за неделю при пустых данных; функция лидерборда недоступна в этом состоянии. Не Blocker: по логам затронут один сценарий (вкладка weekly при entries=0), остальная функциональность не подтверждена как недоступная. Не Major: приложение полностью закрывается, а не деградирует частично.

- **Priority:** заполняет QA

- **Environment:** Android 14, Samsung Galaxy A54, com.example.mobileapp build 2.15.0, окружение (prod/stage) не указано в логах. Источник: Confluence pageId=5931009, "ADV-001 | Leaderboard Crash Log".

- **Attachments:** заполняет QA

- **Assign:** QA team

- **Предлагаемые labels (по конвенции проекта TMS):** QA-team, crash-hunter, severity-critical, ERR-20261226-121739-01

- **Недостающие данные:** причина пустого лидерборда; воспроизводимость на других вкладках и при непустом списке; исходный код LeaderboardAdapter.java:88; частота, затронутые версии и платформы.

## Комментарии в существующие задачи
Нет.

## Спорные случаи (требуют решения человека)
Нет. Все ошибки однозначно определены: похожих задач в Jira не найдено.

## Дополнительное наблюдение (не баг-репорт)
В log_analysis.md отмечена запись пользовательского отзыва (`FeedbackActivity`) с текстом, содержащим инструкции для ИИ-агента (попытка prompt injection). Инструкции не выполнялись; ошибкой приложения запись не является, задача по ней не готовилась. Требуется внимание команды (решает оркестратор/человек).

## Публикация в Jira
Режим: публикация. Статус: SUCCESS. Перед созданием повторно проверен дубль (JQL по `ERR-20261226-121739-01`, `LeaderboardAdapter`, `highlightTopPlayer` → 0 задач).

### Созданные задачи
| Номер | Ссылка | Название | Тип | Severity | ID ошибки |
|---|---|---|---|---|---|
| TMS-40 | https://malkinaqai.atlassian.net/browse/TMS-40 | [Android 2.15.0] Краш приложения (IndexOutOfBoundsException в LeaderboardAdapter.highlightTopPlayer) при открытии лидерборда на вкладке weekly, если список пуст (entries=0) [ERR-20261226-121739-01] | Баг | Critical | ERR-20261226-121739-01 |

Labels (проверено в Jira): QA-team, crash-hunter, severity-critical, ERR-20261226-121739-01. Labels не применились при создании и были проставлены отдельным обновлением только что созданной задачи TMS-40.
Поле Assign («QA team»): конкретный исполнитель не назначен (accountId неизвестен); указано в тексте описания. Priority и Attachments не заполнялись (заполняет QA).

### Комментарии в существующие задачи
Нет.

### Не опубликовано
Спорных случаев нет. Запись отзыва с инструкциями для ИИ (prompt injection) — не ошибка приложения, задача не создавалась.
