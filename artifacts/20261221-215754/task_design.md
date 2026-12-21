# Task Design — run_id 20261221-215754

Режим: подготовка (в Jira ничего не создано).
Источник: artifacts/20261221-215754/log_analysis.md
Jira project key: TMS

## Итог
- Ошибок в log_analysis.md: 1
- Новых баг-репортов: 1 (ERR-20261221-215754-01)
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Результаты поиска дублей в Jira (project TMS)
Поиск по: `NullPointerException`, `DailyRewardActivity`, `rewardConfig`, `SocketTimeoutException`, `ConfigManager`, ID ошибки, `daily rewards`, `config`, `crash`, `награ`.

| Задача | Название (кратко) | Вывод |
|---|---|---|
| TMS-29 | NullPointerException в `ShopActivity.renderFeaturedOffer` при пустом кэше офферов [ERR-20261221-214819-01] | Не дубль: другой экран и другой null-объект (`Offer`, а не `RewardConfig`); нет цепочки таймаут → пустой конфиг → ошибка парсинга. Сходство только в классе ошибки (NPE при пустых данных) |
| TMS-6 | NullReferenceException в `BonusPopup.ShowCoupon` при day=7 [ERR-20261214-170911-01] | Не дубль: другая сборка (2.14.0), другой компонент, другая причина (купон отсутствует в content bundle) |
| TMS-15 | OutOfMemoryError в `PhotoAttachAdapter.loadPreview` | Не связано |

Задач с той же ошибкой (`DailyRewardActivity.loadRewards`, `RewardConfig.getRewardsForDay`) не найдено. Неоднозначных совпадений нет, поэтому спорных случаев нет.

---

## Баг-репорты (отсортированы по Severity: Blocker → Critical → Major → Minor)

### 1. [Critical] ERR-20261221-215754-01

**ID ошибки:** ERR-20261221-215754-01

**Summary:** [Android 2.15.0] Краш приложения (NullPointerException в DailyRewardActivity.loadRewards) при открытии ежедневных наград (day=5), если конфиг не загружен (SocketTimeoutException) и rewardConfig=null [ERR-20261221-215754-01]

**Precondition:**
- Пользователь авторизован, сессия восстановлена автоматически (`AuthManager: User session restored`).
- Удалённый конфиг не загрузился: запрос к `config.example.com` завершился по таймауту 15000 мс.
- Кэшированного конфига нет (`Cached config not found, using empty config`), используется пустой конфиг.
- Причина отсутствия кэша не установлена (первый запуск, очистка кэша или другое).

**Steps:** точные шаги воспроизведения неизвестны. По логам действия пользователя были такими:
1. Запустить приложение (build 2.15.0, Android 11). Сессия восстанавливается автоматически.
2. Приложение запрашивает удалённый конфиг, ответа нет 15 секунд, запрос завершается по таймауту.
3. Главное меню загружается (1173 мс) без видимых ошибок.
4. Открыть экран ежедневных наград (`Opening daily rewards, day=5`).
5. Приложение аварийно завершается примерно через 15 мс после открытия экрана.

Не известно, как воспроизвести недоступность сервера конфигурации и отсутствие кэша. Воспроизводимость не подтверждена: в логах один случай.

**Actual result:** При открытии экрана ежедневных наград приложение аварийно завершается: `DailyRewardActivity.loadRewards` (DailyRewardActivity.java:84, вызов из `onCreate`, DailyRewardActivity.java:52) вызывает `RewardConfig.getRewardsForDay(int)` на null-объекте, возникает `java.lang.NullPointerException`, процесс завершается сигналом SIG: 9. Причина не установлена полностью. По логам цепочка такая: таймаут запроса конфига → кэша нет → пустой конфиг → `JSONException: End of input at character 0` в `ConfigParser` → в конфиге нет секции `daily_rewards`, `rewardConfig=null` → NPE. Предположительно (не подтверждено) в `DailyRewardActivity.loadRewards` нет проверки `rewardConfig` на null, а у приложения нет дефолтного конфига для запуска без сети или без кэша. Причину таймаута (сервер, сеть пользователя, DNS, блокировка) логи не показывают, это требует уточнения.

**Фрагмент лога:**
```
12-20 15:07:42.740  6215  6302 D ConfigManager: Requesting remote config, url=https://config.example.com/v1/mobileapp?build=2.15.0
12-20 15:07:57.745  6215  6302 E ConfigManager: Remote config request failed
12-20 15:07:57.745  6215  6302 E ConfigManager: java.net.SocketTimeoutException: timeout after 15000 ms
12-20 15:07:57.745  6215  6302 E ConfigManager: 	at com.example.mobileapp.network.HttpClient.execute(HttpClient.java:211)
12-20 15:07:57.745  6215  6302 E ConfigManager: 	at com.example.mobileapp.config.ConfigManager.fetchRemote(ConfigManager.java:74)
12-20 15:07:57.749  6215  6302 W ConfigManager: Falling back to cached config
12-20 15:07:57.752  6215  6302 W ConfigManager: Cached config not found, using empty config
12-20 15:07:57.760  6215  6302 E ConfigParser: Failed to parse config
12-20 15:07:57.760  6215  6302 E ConfigParser: org.json.JSONException: End of input at character 0 of 
12-20 15:07:57.760  6215  6302 E ConfigParser: 	at org.json.JSONTokener.syntaxError(JSONTokener.java:460)
12-20 15:07:57.760  6215  6302 E ConfigParser: 	at org.json.JSONTokener.nextValue(JSONTokener.java:101)
12-20 15:07:57.760  6215  6302 E ConfigParser: 	at com.example.mobileapp.config.ConfigParser.parse(ConfigParser.java:38)
12-20 15:07:57.766  6215  6302 W RewardConfigProvider: Section "daily_rewards" is missing in config, rewardConfig=null
12-20 15:07:58.904  6215  6215 I MainMenu: Main menu loaded in 1173 ms
12-20 15:08:01.512  6215  6215 I DailyRewardActivity: Opening daily rewards, day=5
12-20 15:08:01.527  6215  6215 E AndroidRuntime: FATAL EXCEPTION: main
12-20 15:08:01.527  6215  6215 E AndroidRuntime: Process: com.example.mobileapp, PID: 6215
12-20 15:08:01.527  6215  6215 E AndroidRuntime: java.lang.NullPointerException: Attempt to invoke virtual method 'java.util.List com.example.mobileapp.config.RewardConfig.getRewardsForDay(int)' on a null object reference
12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.loadRewards(DailyRewardActivity.java:84)
12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.onCreate(DailyRewardActivity.java:52)
12-20 15:08:01.539  6215  6215 I Process : Sending signal. PID: 6215 SIG: 9
```
(Фрагмент сокращён: опущены строки контекста о пользователе и системные фреймы стектрейса. Персональные данные в логе заменены метками.)

**Expected result:** требует уточнения. Из логов следует только, что приложение не должно аварийно завершаться при отсутствии конфига наград. Какое поведение нужно (дефолтный конфиг, сообщение об ошибке, повторная загрузка конфига), логи не показывают.

**Блокер для пользователя:** да, в зафиксированном сценарии. Приложение аварийно закрывается при открытии экрана ежедневных наград, пользователь не может его использовать. Влияние на других пользователей и воспроизводимость не известны: в логах один случай на одном устройстве.

**Severity:** Critical. Краш в основном пользовательском сценарии (ежедневные награды), пользователь не получает доступ к функции, пока конфиг не загрузится. Потери данных и недоступности всего приложения по логам нет, главное меню работает, поэтому не Blocker. Масштаб не подтверждён.

**Priority:** заполняет QA

**Environment:** платформа Android 11, приложение com.example.mobileapp, build 2.15.0, устройство Xiaomi Redmi 9A (ram_total_mb=2048, heap_max_mb=192), сервер конфигурации config.example.com (версия backend неизвестна). Связь с ограниченной памятью в логах не подтверждена.

**Attachments:** заполняет QA

**Assign:** QA team

---

## Комментарии в существующие задачи
Нет.

## Спорные случаи (требуют решения человека)
Нет. Похожие задачи TMS-29 и TMS-6 проверены, они однозначно относятся к другим ошибкам.

## Недостающие данные (для уточнения)
- Статус `config.example.com` на момент 12-20 ~15:07:42 и состояние сети на устройстве.
- Был ли это первый запуск или кэш очищен.
- Исходный код `DailyRewardActivity.java:84` и `RewardConfigProvider`.
- Воспроизводимость: повторяется ли падение при каждом запуске без сети или без кэша.
- Год в логах не указан.

## Публикация в Jira
Режим публикации выполнен. Перед созданием проверена идемпотентность: поиск `project = TMS AND text ~ "ERR-20261221-215754-01"` вернул 0 задач.

### Созданные задачи
| Номер | Ссылка | Название | Тип | Severity |
|---|---|---|---|---|
| TMS-32 | https://malkinaqai.atlassian.net/browse/TMS-32 | [Android 2.15.0] Краш приложения (NullPointerException в DailyRewardActivity.loadRewards) при открытии ежедневных наград (day=5), если конфиг не загружен (SocketTimeoutException) и rewardConfig=null [ERR-20261221-215754-01] | Баг | Critical |

Создание подтверждено повторным поиском в Jira (статус «К выполнению»).

### Задачи с добавленным комментарием
Нет.

### Примечания к публикации
- Поле Priority не заполнялось (заполняет QA); Severity указан в описании задачи.
- Assignee не назначен: «QA team» не является конкретным пользователем Jira, назначение остаётся за QA.
- Attachments не добавлялись (заполняет QA).
- Спорные случаи не публиковались (их нет).
