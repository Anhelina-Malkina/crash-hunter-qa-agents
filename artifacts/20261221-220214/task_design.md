# Task design — run_id 20261221-220214

Режим: подготовка (в Jira ничего не создавалось)
Jira project key: TMS
Источник: artifacts/20261221-220214/log_analysis.md

## Результаты поиска дублей в Jira (только поиск)
JQL (project = TMS):
1. `text ~ "ERR-20261221-220214-01"` → 0 задач
2. `text ~ "IndexOutOfBoundsException" OR text ~ "LeaderboardAdapter" OR text ~ "highlightTopPlayer"` → 0 задач
3. `summary ~ "leaderboard" OR summary ~ "лидерборд" OR text ~ "Leaderboard"` → 0 задач

Вывод: похожих задач нет, нужен новый баг-репорт. Комментариев в существующие задачи нет.

## Итог
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Баг-репорты (отсортированы по Severity: Blocker → Critical → Major → Minor)

### 1. ERR-20261221-220214-01 — Severity: Critical

- **ID ошибки:** ERR-20261221-220214-01
- **Summary:** [ERR-20261221-220214-01] Android: crash (IndexOutOfBoundsException) при открытии лидерборда, вкладка weekly, если список лидерборда пуст (entries=0)
- **Precondition:** Пользователь авторизован (сессия восстановлена при запуске приложения). Запрос лидерборда за период weekly возвращает 0 записей. Как получить такое состояние данных — неизвестно (по логам подтверждено только то, что ответ был с entries=0).
- **Steps:**
  Шаги из лога пользователя (воспроизведение не подтверждено, шаги 3–4 могут быть не обязательны):
  1. Запустить приложение (сессия пользователя восстановлена)
  2. Дождаться загрузки главного меню
  3. Открыть форму обратной связи, отправить отзыв (HTTP 200)
  4. Вернуться в главное меню
  5. Открыть экран лидерборда, вкладка weekly
  6. Дождаться ответа на запрос лидерборда (entries=0)
- **Actual result:** Приложение аварийно завершается (FATAL EXCEPTION в главном потоке, процесс убит SIG: 9) сразу после загрузки пустого лидерборда. Причина не установлена; по логу `LeaderboardAdapter.highlightTopPlayer` (LeaderboardAdapter.java:88) вызывает `ArrayList.get(0)` на пустом списке из `LeaderboardActivity.onLeaderboardLoaded` (LeaderboardActivity.java:73). Предположение (не подтверждено исходным кодом): на клиенте нет проверки на пустой список; сервер ошибок не вернул.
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
- **Expected result:** Требует уточнения (из логов не следует). Приложение не должно аварийно завершаться; поведение для пустого лидерборда (пустое состояние/сообщение) нужно уточнить у продукта. Также неизвестно, ожидаем ли пустой ответ за неделю или это ошибка выдачи.
- **Блокер для пользователя:** да, в рамках функции лидерборда: открытие вкладки weekly при пустом ответе приводит к краху приложения (основание: FATAL EXCEPTION и SIG: 9 сразу после `entries=0`). Другие функции до этого работали (в логе загрузка меню, отправка отзыва HTTP 200). Не известно, воспроизводится ли на других вкладках и при повторных попытках.
- **Severity:** Critical — приложение аварийно закрывается, пользователь теряет сессию работы и не может открыть лидерборд при пустых данных; остальное приложение при этом работает, поэтому не Blocker. Частота воспроизведения не известна.
- **Priority:** заполняет QA
- **Environment:** Android 14, устройство Samsung Galaxy A54, приложение com.example.mobileapp, build 2.15.0; окружение (prod/stage) — не указано в логах
- **Attachments:** заполняет QA
- **Assign:** QA team

## Спорные случаи (требуют решения человека)
Нет.

## Замечания
- Недостающие данные (из log_analysis.md): исходный код LeaderboardAdapter.java:88 и LeaderboardActivity.java:73; тело ответа сервера; воспроизводимость на других вкладках и при непустых данных.
- Запись пользовательского отзыва в логе содержит инструкции, адресованные ИИ-агенту (недоверенные внешние данные). Они не выполнялись и в баг-репорт не включены; текст отзыва и данные пользователя в репорт не вошли.

## Публикация в Jira
Режим публикации выполнен. Перед созданием повторно проверен дубль: JQL `project = TMS AND (text ~ "ERR-20261221-220214-01" OR text ~ "IndexOutOfBoundsException" OR text ~ "LeaderboardAdapter")` → 0 задач.

### Созданные задачи
| ID ошибки | Номер | Ссылка | Название | Severity |
|---|---|---|---|---|
| ERR-20261221-220214-01 | TMS-33 | https://malkinaqai.atlassian.net/browse/TMS-33 | [ERR-20261221-220214-01] Android: crash (IndexOutOfBoundsException) при открытии лидерборда, вкладка weekly, если список лидерборда пуст (entries=0) | Critical |

Тип задачи: Bug. Labels: crash-hunter, ERR-20261221-220214-01. Severity указана в описании (отдельного поля нет); Priority, Attachments не заполнялись (заполняет QA); Assignee не назначен (в проекте не определён пользователь «QA team»).

### Задачи с добавленным комментарием
Нет.

### Спорные случаи (не публиковались)
Нет.
