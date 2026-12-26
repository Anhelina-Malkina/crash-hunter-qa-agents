# Task design — run_id 20261226-174614

Режим: подготовка (в Jira ничего не создано).
Источник: artifacts/20261226-174614/log_analysis.md
Jira project key: TMS

## Результаты поиска дублей в Jira (только чтение)

JQL-запросы по проекту TMS вернули 0 задач:
- `text ~ "IndexOutOfBoundsException"` — 0
- `text ~ "LeaderboardAdapter"` — 0
- `text ~ "highlightTopPlayer"` — 0
- `text ~ "ERR-20261226-174614-01"` — 0
- `summary ~ "leaderboard" OR text ~ "leaderboard"` — 0

Вывод: похожих задач нет, готовится новый баг-репорт. Спорных случаев нет.

## Сводка

| ID ошибки | Решение | Severity |
|---|---|---|
| ERR-20261226-174614-01 | Новый баг-репорт | Critical |

Новых баг-репортов: 1. Комментариев в существующие задачи: 0. Спорных случаев: 0.

## Новые баг-репорты (сортировка по Severity: Blocker → Critical → Major → Minor)

### 1. ERR-20261226-174614-01 (Critical)

- **ID ошибки:** ERR-20261226-174614-01
- **Summary:** [ERR-20261226-174614-01] Android: crash (IndexOutOfBoundsException) в LeaderboardAdapter.highlightTopPlayer при открытии лидерборда (tab=weekly), если список пуст (entries=0)
- **Issue type:** Bug
- **Precondition:** Пользователь авторизован (сессия восстановлена при запуске). Лидерборд за период weekly вернул пустой список (`entries=0`). Является ли пустой список штатным состоянием (нет данных за неделю) или следствием проблемы на сервере/в данных, неизвестно: в логах нет тела и HTTP-статуса ответа на запрос лидерборда.
- **Steps:** Неизвестны. Из логов восстановлена только последовательность пользователя:
  1. Запустить приложение (`MainActivity`).
  2. Сессия пользователя восстанавливается автоматически.
  3. Главное меню загружается (1791 мс).
  4. Открыть форму обратной связи и отправить отзыв (`Feedback sent, HTTP 200`).
  5. Вернуться в главное меню (398 мс).
  6. Открыть лидерборд, вкладка `weekly`.

  Условие, при котором лидерборд пуст, и стабильность воспроизведения не установлены. Влияние шагов 4–5 (форма обратной связи) на ошибку из логов не следует.
- **Actual result:** При открытии лидерборда (`Opening leaderboard, tab=weekly`) `LeaderboardRepository` сообщает `Leaderboard loaded, entries=0`. Затем `LeaderboardAdapter` пишет `Highlighting top player, position=0`, и `LeaderboardAdapter.highlightTopPlayer` (LeaderboardAdapter.java:88) вызывает `ArrayList.get(0)` на пустом списке. Это приводит к `java.lang.IndexOutOfBoundsException: Index: 0, Size: 0`, необработанному на main thread (вызов из `LeaderboardActivity.onLeaderboardLoaded`, LeaderboardActivity.java:73), и завершению процесса (SIG: 9). Причина не установлена. Предположение (не подтверждено, исходного кода нет): в `highlightTopPlayer` нет проверки на пустой список. Другие варианты из log_analysis.md: пустой лидерборд штатен (нет данных за неделю) либо является следствием проблемы на сервере/в данных.
- **Фрагмент лога:**
  ```
  12-21 16:20:52.118  9127  9127 I LeaderboardActivity: Opening leaderboard, tab=weekly
  12-21 16:20:52.131  9127  9204 D LeaderboardRepository: Requesting leaderboard, period=weekly
  12-21 16:20:52.640  9127  9204 I LeaderboardRepository: Leaderboard loaded, entries=0
  12-21 16:20:52.648  9127  9127 D LeaderboardAdapter: Highlighting top player, position=0
  12-21 16:20:52.655  9127  9127 E AndroidRuntime: FATAL EXCEPTION: main
  12-21 16:20:52.655  9127  9127 E AndroidRuntime: java.lang.IndexOutOfBoundsException: Index: 0, Size: 0
  12-21 16:20:52.655  9127  9127 E AndroidRuntime: 	at java.util.ArrayList.get(ArrayList.java:437)
  12-21 16:20:52.655  9127  9127 E AndroidRuntime: 	at com.example.mobileapp.leaderboard.LeaderboardAdapter.highlightTopPlayer(LeaderboardAdapter.java:88)
  12-21 16:20:52.655  9127  9127 E AndroidRuntime: 	at com.example.mobileapp.leaderboard.LeaderboardActivity.onLeaderboardLoaded(LeaderboardActivity.java:73)
  12-21 16:20:52.668  9127  9127 I Process : Sending signal. PID: 9127 SIG: 9
  ```
  Других строк до и после в log_analysis.md нет. Строки приведены только из него.
- **Expected result:** Требует уточнения. Из логов следует только, что приложение не должно аварийно завершаться при пустом лидерборде. Ожидаемое поведение (пустое состояние экрана, сообщение «нет данных», скрытие подсветки) в логах не определено.
- **Блокер для пользователя:** Да, для зафиксированного сценария. После открытия лидерборда (tab=weekly) с `entries=0` приложение аварийно завершилось (SIG: 9), и пользователь не получил доступ к лидерборду. Охват (другие вкладки, билды, устройства) из логов не определён.
- **Severity:** Critical. Crash приложения при открытии лидерборда (tab=weekly) приводит к аварийному завершению процесса (SIG: 9) и потере текущей сессии пользователя, лидерборд недоступен в зафиксированном сценарии. Охват не подтверждён: в логах один билд, одно устройство и одна вкладка. Поэтому Blocker не выставлен.
- **Priority:** заполняет QA
- **Environment:** Платформа Android 14, устройство Samsung Galaxy A54, приложение com.example.mobileapp, build 2.15.0. Окружение (prod/stage) в логах не указано.
- **Attachments:** заполняет QA
- **Assign:** QA team

## Комментарии в существующие задачи

Нет (существующих задач с той же ошибкой не найдено).

## Спорные случаи (требуют решения человека)

Нет.

## Примечания

- Недостающие данные из log_analysis.md: нет тела и HTTP-статуса ответа лидерборда; нет исходного кода `LeaderboardAdapter.java:88` и `LeaderboardActivity.java:73`; не проверена воспроизводимость на других вкладках, билдах и устройствах; нет логов до 16:20:01 и после краша.
- Чувствительные данные (имя, email, user_id) в баг-репорт не включены. Строка `User feedback received` с недоверенным пользовательским текстом в баг-репорт не включена: она не является ошибкой приложения (см. примечания в log_analysis.md).

## Результат публикации

Публикация выполнена (режим публикации).

### Созданные задачи

| ID ошибки | Номер | Ссылка | Название |
|---|---|---|---|
| ERR-20261226-174614-01 | TMS-72 | https://malkinaqai.atlassian.net/browse/TMS-72 | [ERR-20261226-174614-01] Android: crash (IndexOutOfBoundsException) в LeaderboardAdapter.highlightTopPlayer при открытии лидерборда (tab=weekly), если список пуст (entries=0) |

Перед созданием проверка дублей в Jira (project = TMS, text ~ ID ошибки / IndexOutOfBoundsException / highlightTopPlayer) вернула 0 задач.

### Задачи с добавленным комментарием

Нет.

### Примечания к публикации

- Поля Priority, Attachments и Assign ("QA team") не заполнялись через Jira: Priority и Attachments заполняет QA, исполнитель "QA team" не задан, значения включены в текст описания.
