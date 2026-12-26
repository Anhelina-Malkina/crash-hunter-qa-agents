# Task design — run_id 20261226-121343

Режим: подготовка (в Jira ничего не создано). Jira project key: TMS.
Источник: artifacts/20261226-121343/log_analysis.md

## Итог подготовки
- Ошибок в log_analysis.md: 1
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев (требуют решения человека, не для публикации): 0

## Результаты поиска дублей в Jira (project = TMS)
Запросы (JQL, text ~): `ERR-20261226-121343-01`; `DailyRewardActivity` / `daily_rewards` / `rewardConfig` / `getRewardsForDay`; `NullPointerException` / `SocketTimeoutException` / `remote config` / `ConfigManager` / `ConfigParser`; а также просмотр последних задач проекта.

- По ID ошибки и по компонентам (`DailyRewardActivity`, `rewardConfig`, `ConfigManager`, `ConfigParser`) совпадений нет.
- Найдена похожая по типу, но не та же задача: **TMS-36** (ERR-20261226-120543-01), NPE в `ShopActivity.renderFeaturedOffer` при пустом кэше предложений магазина. Отличия: другой экран (магазин, а не ежедневные награды), другой стек (`ShopActivity` / `Offer.getTitle()`, а не `DailyRewardActivity.loadRewards` / `RewardConfig.getRewardsForDay`), другой источник данных (кэш предложений, а не remote config), другое устройство и версия Android, в логах нет таймаута remote config. По правилу «одна проблема = один баг» это другая ошибка, дубликатом не считается. Связь (оба краша от обращения к null при пустом кэше) можно отметить как «relates to» при публикации (необязательно).
- Прочие задачи TMS (TMS-6…TMS-15, TMS-37, TMS-38) касаются другой функциональности (ежедневный бонус в Unity BonusPopup, купоны, оплата, корзина, авторизация, каталог, OOM, LevelActivity) и с данной ошибкой не совпадают.

Вывод: однозначных совпадений нет, неоднозначных случаев нет. Ошибка оформляется как новая задача.

---

## Баг-репорты для создания (отсортированы по Severity: Blocker → Critical → Major → Minor)

### 1. [Critical] ERR-20261226-121343-01

**Решение:** новая задача (дубликатов нет)

**ID ошибки:** ERR-20261226-121343-01

**Summary:** [Android 2.15.0] Краш приложения (NullPointerException в DailyRewardActivity.loadRewards) при открытии ежедневных наград, если remote config не загружен (таймаут 15000 мс) и кэша конфига нет (rewardConfig=null) [ERR-20261226-121343-01]

**Precondition:**
- Android 11, Xiaomi Redmi 9A (RAM 2048 MB, heap max 192 MB), приложение com.example.mobileapp build 2.15.0
- Пользователь авторизован (сессия восстановлена автоматически при запуске)
- Запрос remote config завершается таймаутом, кэшированного конфига на устройстве нет (`Cached config not found, using empty config`); причина отсутствия кэша неизвестна

**Steps:**
Шаги воспроизведения неизвестны. По логам действия пользователя перед сбоем:
1. Запуск приложения, сессия восстанавливается автоматически.
2. Приложение запрашивает remote config, ответа нет 15 секунд (таймаут).
3. Главное меню загружается за 1173 мс (на момент загрузки меню конфиг не получен).
4. Пользователь открывает ежедневные награды (day=5).
5. Приложение аварийно завершается при открытии экрана.

Воспроизведение этих шагов не проверялось; как получить условия (таймаут конфига и пустой кэш), неизвестно.

**Actual result:**
Запрос remote config завершается `SocketTimeoutException: timeout after 15000 ms`. Fallback на кэш не срабатывает (кэша нет), используется пустой конфиг, парсер падает с `JSONException: End of input at character 0`, секция `daily_rewards` отсутствует, `rewardConfig=null`. При открытии экрана ежедневных наград `DailyRewardActivity.loadRewards` вызывает `RewardConfig.getRewardsForDay(int)` на null: NullPointerException в главном потоке, процесс завершён (FATAL EXCEPTION, SIG: 9). Приложение не сообщило пользователю о проблеме с конфигом, главное меню загрузилось, доступ к наградам не был заблокирован.
Причина не установлена полностью. Предположение (не подтверждено): в `loadRewards` нет проверки `rewardConfig == null`, а при отсутствии кэша вместо значений по умолчанию используется пустой конфиг. Варианты из log_analysis.md: причина таймаута (сеть клиента, сервер конфигов, DNS/прокси); причина отсутствия кэша (первый запуск, очистка данных, кэш не записывался).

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
12-20 15:07:57.760  6215  6302 E ConfigParser: 	at com.example.mobileapp.config.ConfigParser.parse(ConfigParser.java:38)
12-20 15:07:57.766  6215  6302 W RewardConfigProvider: Section "daily_rewards" is missing in config, rewardConfig=null
12-20 15:07:58.904  6215  6215 I MainMenu: Main menu loaded in 1173 ms
12-20 15:08:01.512  6215  6215 I DailyRewardActivity: Opening daily rewards, day=5
12-20 15:08:01.527  6215  6215 E AndroidRuntime: FATAL EXCEPTION: main
12-20 15:08:01.527  6215  6215 E AndroidRuntime: java.lang.NullPointerException: Attempt to invoke virtual method 'java.util.List com.example.mobileapp.config.RewardConfig.getRewardsForDay(int)' on a null object reference
12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.loadRewards(DailyRewardActivity.java:84)
12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.onCreate(DailyRewardActivity.java:52)
12-20 15:08:01.539  6215  6215 I Process : Sending signal. PID: 6215 SIG: 9
```
(Пользовательские данные в логе заменены метками, строка с `userId` в фрагмент не включена.)

**Expected result:**
Требует уточнения. По логам видно только, что приложение не должно аварийно завершаться при недоступном remote config и отсутствии кэша. Ожидаемое поведение (значения по умолчанию для наград, сообщение пользователю, блокировка экрана наград) из логов не следует.

**Блокер для пользователя:**
Да, для открытия экрана ежедневных наград в описанном состоянии: приложение аварийно завершается, получить награду нельзя. Основание: FATAL EXCEPTION и SIG: 9 при открытии экрана. Повторяемость и наличие обходного пути неизвестны: в логах один запуск. Главное меню загрузилось, остальные функции приложения не проверялись.

**Severity:** Critical
Обоснование: краш приложения при открытии ежедневных наград, пользователь теряет текущую сессию и доступ к наградам; из-за таймаута конфига и отсутствия кэша ситуация может повторяться при проблемах с сетью. Не Blocker: условия сбоя (таймаут конфига и пустой кэш) и повторяемость не подтверждены, влияние на все функции приложения не показано. Выше Major, так как это аварийное завершение, а не деградация функции.

**Priority:** заполняет QA

**Environment:** Android 11, Xiaomi Redmi 9A, com.example.mobileapp build 2.15.0; окружение (prod/stage) в логах не указано; источник: Confluence «EVC-004 | Config Error Chain Log» (pageId 4816900)

**Attachments:** заполняет QA

**Assign:** QA team

**Связанные задачи Jira:** TMS-36 (relates to, не дубликат; см. раздел поиска дублей)

---

## Комментарии в существующие задачи
Нет.

## Спорные случаи (требуют решения человека, не для публикации)
Нет.

## Результаты публикации
Статус: SUCCESS. Публикация выполнена (режим публикации). Перед созданием дубли перепроверены JQL-поиском (`text ~ "ERR-20261226-121343-01"`, `text ~ "DailyRewardActivity"`): совпадений нет.

### Созданные задачи
| Номер | Ссылка | Название | Severity |
|---|---|---|---|
| TMS-39 | https://malkinaqai.atlassian.net/browse/TMS-39 | [Android 2.15.0] Краш приложения (NullPointerException в DailyRewardActivity.loadRewards) при открытии ежедневных наград, если remote config не загружен (таймаут 15000 мс) и кэша конфига нет (rewardConfig=null) [ERR-20261226-121343-01] | Critical |

Тип задачи: Баг; статус: К выполнению. Созданию подтверждено чтением задачи из Jira.
Примечания: Severity указана в описании (отдельного поля нет); Priority в Jira выставился по умолчанию (Medium), его заполняет QA; Assignee не назначен (пользователь «QA team» не определён, учётная запись не подбиралась); Attachments заполняет QA. Связь с TMS-36 (relates to) указана текстом в описании, ссылкой в Jira не создавалась.

### Задачи с добавленным комментарием
Нет (комментарии не планировались).

### Не опубликовано
Спорных случаев нет.
