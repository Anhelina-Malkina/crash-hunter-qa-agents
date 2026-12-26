# Task design — run_id 20261226-174248

## Статус
- Режим: подготовка выполнена, затем публикация выполнена (создана TMS-71)
- Источник: artifacts/20261226-174248/log_analysis.md
- Jira project key: TMS
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Результат поиска дублей в Jira (только чтение)
Запросы JQL по проекту TMS:
- `text ~ "ERR-20261226-174248-01"` — задач нет
- `DailyRewardActivity / RewardConfig / getRewardsForDay` — задач нет
- `SocketTimeoutException / remote config / ConfigManager / ConfigParser` — задач нет
- `NullPointerException` — найдена TMS-68 (`[ERR-20261226-173445-01] Android: crash (NullPointerException) в ShopActivity.renderFeaturedOffer ...`, статус «К выполнению»)

Вывод: TMS-68 — другой сбой (ShopActivity, магазин, пустой кэш предложений), экран, компонент и цепочка ошибок отличаются. Совпадения с ERR-20261226-174248-01 нет. Дублей нет, спорных случаев нет.

## Список задач (сортировка по Severity: Blocker → Critical → Major → Minor)

### 1. Новый баг-репорт — Severity: Critical

- **ID ошибки:** ERR-20261226-174248-01
- **Summary:** [ERR-20261226-174248-01] Android: crash (NullPointerException) в DailyRewardActivity.loadRewards при открытии экрана ежедневных наград (day=5), если remote config не загружен (таймаут 15 с) и кэша нет (rewardConfig=null)
- **Issue type:** Bug (в проекте TMS тип задач называется «Баг», при публикации проверить имя типа)
- **Precondition:** Приложение запущено, сессия пользователя восстановлена автоматически. Запрос remote config завершился таймаутом (15000 ms), кэшированного config нет, используется пустой config (`rewardConfig=null`). Причина таймаута и причина отсутствия кэша неизвестны: в логах нет сведений о сети, ответе сервера и предыдущих запусках.
- **Steps:** Неизвестны. Из логов восстановлена только последовательность:
  1. Запустить приложение. Сессия восстанавливается автоматически (`AuthManager: User session restored`).
  2. В фоне приложение запрашивает remote config и не получает ответ в течение 15 секунд.
  3. Главное меню загружается (1173 ms).
  4. Открыть экран ежедневных наград (`DailyRewardActivity`, day=5).

  Условия недоступности config и стабильность воспроизведения не установлены: в логах один случай.
- **Actual result:** Запрос remote config завершается `SocketTimeoutException` (timeout after 15000 ms). Fallback на кэш не срабатывает: кэшированного config нет, используется пустой config. Парсер выбрасывает `JSONException: End of input at character 0`, секция `daily_rewards` отсутствует, `rewardConfig=null`. При открытии экрана `DailyRewardActivity.loadRewards` (DailyRewardActivity.java:84) вызывает `RewardConfig.getRewardsForDay(int)` на null. Возникает `java.lang.NullPointerException` в `DailyRewardActivity.onCreate` (DailyRewardActivity.java:52), процесс завершается (SIG: 9). Причина не установлена. Варианты из log_analysis.md: первопричина — недоступность remote config при отсутствии кэша (сеть устройства или сервер config, по логам не определить); прямая причина падения — нет проверки на null и нет безопасного значения по умолчанию для `rewardConfig` в `loadRewards` (предположение, код не проверялся).
- **Фрагмент лога:**
  ```
  12-20 15:07:57.745  6215  6302 E ConfigManager: java.net.SocketTimeoutException: timeout after 15000 ms
  12-20 15:07:57.745  6215  6302 E ConfigManager: 	at com.example.mobileapp.network.HttpClient.execute(HttpClient.java:211)
  12-20 15:07:57.745  6215  6302 E ConfigManager: 	at com.example.mobileapp.config.ConfigManager.fetchRemote(ConfigManager.java:74)
  12-20 15:07:57.749  6215  6302 W ConfigManager: Falling back to cached config
  12-20 15:07:57.752  6215  6302 W ConfigManager: Cached config not found, using empty config
  12-20 15:07:57.760  6215  6302 E ConfigParser: Failed to parse config
  12-20 15:07:57.760  6215  6302 E ConfigParser: org.json.JSONException: End of input at character 0 of 
  12-20 15:07:57.766  6215  6302 W RewardConfigProvider: Section "daily_rewards" is missing in config, rewardConfig=null
  12-20 15:08:01.512  6215  6215 I DailyRewardActivity: Opening daily rewards, day=5
  12-20 15:08:01.527  6215  6215 E AndroidRuntime: FATAL EXCEPTION: main
  12-20 15:08:01.527  6215  6215 E AndroidRuntime: java.lang.NullPointerException: Attempt to invoke virtual method 'java.util.List com.example.mobileapp.config.RewardConfig.getRewardsForDay(int)' on a null object reference
  12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.loadRewards(DailyRewardActivity.java:84)
  12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.onCreate(DailyRewardActivity.java:52)
  12-20 15:08:01.539  6215  6215 I Process : Sending signal. PID: 6215 SIG: 9
  ```
  Фрагмент составлен только из строк log_analysis.md (цепочка из 5 звеньев). Других строк до и после в log_analysis.md нет.
- **Expected result:** Требует уточнения. Из логов следует только, что приложение не должно аварийно завершаться при недоступном remote config и отсутствии кэша. Ожидаемое поведение (значения по умолчанию, сообщение пользователю, повторный запрос config) в логах не определено.
- **Блокер для пользователя:** Да, для зафиксированного сценария. После открытия экрана ежедневных наград (day=5) приложение аварийно завершилось (SIG: 9), и пользователь не получил доступ к экрану. Охват (другие дни, устройства, билды, повторный запуск) из логов не определён.
- **Severity:** Critical. Crash приложения (SIG: 9) при открытии экрана ежедневных наград делает экран недоступным для пользователя в зафиксированном сценарии. Охват не подтверждён: в логах один случай, один билд, одно устройство, один день (day=5). Влияния на остальные функции не зафиксировано: главное меню загрузилось. Поэтому Blocker не выставлен.
- **Priority:** заполняет QA
- **Environment:** Платформа Android 11, устройство Xiaomi Redmi 9A (RAM 2048 MB, heap max 192 MB), приложение com.example.mobileapp, build 2.15.0. Окружение (prod/stage) в логах не указано.
- **Attachments:** заполняет QA
- **Assign:** QA team

## Комментарии в существующие задачи
Нет. Задач с той же ошибкой в Jira не найдено.

## Спорные случаи (требуют решения человека)
Нет.

## Данные, которых не хватает (не придуманы)
- Причина таймаута запроса config (сеть устройства или сервер config)
- Первый ли это запуск или кэш был очищен ранее
- Содержимое пустого config, переданного в парсер
- Код `DailyRewardActivity.loadRewards` и `RewardConfigProvider`
- Стабильность воспроизведения
- Окружение (prod/stage)

## Публикация в Jira
Режим публикации выполнен. Перед созданием проверена идемпотентность: поиск `project = TMS AND (text ~ "ERR-20261226-174248-01" OR summary ~ ...)` задач не нашёл. После создания подтверждено: в Jira ровно одна задача с этим ID ошибки.

### Созданные задачи
| Номер | Ссылка | ID ошибки | Название | Severity | Статус |
|---|---|---|---|---|---|
| TMS-71 | https://malkinaqai.atlassian.net/browse/TMS-71 | ERR-20261226-174248-01 | [ERR-20261226-174248-01] Android: crash (NullPointerException) в DailyRewardActivity.loadRewards при открытии экрана ежедневных наград (day=5), если remote config не загружен (таймаут 15 с) и кэша нет (rewardConfig=null) | Critical | К выполнению |

Тип задачи: «Баг». Severity указан в описании (отдельного поля Severity через API не заполнялось).

### Задачи с добавленным комментарием
Нет.

### Замечания
- Assignee не назначен: пользователь «QA team» не указан как accountId, назначение остаётся за QA. Значение «QA team» записано в описании в поле Assign.
- Поле Priority я не заполнял. Jira выставила значение по умолчанию Medium, QA должен проверить его.
- Attachments не добавлялись (заполняет QA).
