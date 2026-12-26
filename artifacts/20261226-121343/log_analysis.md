# Анализ логов — run_id 20261226-121343

## Краткое описание логов
- Источник: Confluence, pageId 4816900, страница «EVC-004 | Config Error Chain Log»
- Период: 12-20 15:07:42.118 – 15:08:01.539 (около 19 секунд)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=11, device="Xiaomi Redmi 9A", ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные (имя, email, user_id) заменены метками до анализа: `<USER_NAME>`, `<EMAIL>`, `<USER_ID>`
- Найдено ошибок: 1. Это цепочка, в которой первопричина ведёт к crash. Все записи E и W относятся к ней.

## Ошибки

### ERR-20261226-121343-01

**Тип:** crash. Это FATAL EXCEPTION `java.lang.NullPointerException`, процесс завершён сигналом SIG: 9. Первопричина цепочки — `error` (SocketTimeoutException). Промежуточные звенья — `error` и `warn`.

**Название:** Crash при открытии экрана ежедневных наград (DailyRewardActivity) после неудачной загрузки remote config без кэша

**Шаги пользователя перед ошибкой** (восстановлены по логам):
1. Пользователь запускает приложение (build 2.15.0, Android 11, Xiaomi Redmi 9A). Сессия восстанавливается автоматически.
2. Приложение запрашивает remote config. Ответа нет 15 секунд.
3. Главное меню загружается за 1173 мс (на момент загрузки меню конфиг не получен).
4. Пользователь открывает ежедневные награды (день 5).
5. Приложение падает при открытии экрана.

**Место сбоя:** клиент. Исключение возникает в коде приложения (`DailyRewardActivity.loadRewards`). Первопричина цепочки — недоступность или таймаут ответа сервера конфигурации. Причину таймаута по логам определить нельзя: сеть клиента, сервер конфигов или DNS.

**Цепочка событий (в порядке времени):**
1. Запрос remote config завершается таймаутом (первопричина).
2. Fallback на кэш не срабатывает: кэша нет, используется пустой конфиг.
3. Парсинг пустого конфига падает с JSONException.
4. В конфиге нет секции `daily_rewards`, `rewardConfig=null`.
5. `DailyRewardActivity.loadRewards` обращается к `rewardConfig` без проверки на null и падает с NPE (crash).

**Предполагаемая причина (предположение, не подтверждённый факт):**
- Запрос remote config завершился таймаутом 15000 мс. Кэшированного конфига на устройстве нет (возможно, это первый запуск или кэш не создавался/очищен).
- Вместо корректного fallback (значения по умолчанию или обработка недоступности конфига) приложение использует пустую строку как конфиг. Парсер на ней падает, `rewardConfig` остаётся null.
- `DailyRewardActivity.loadRewards` не обрабатывает `rewardConfig == null` и вызывает `getRewardsForDay(int)` на null. Это приводит к NPE и crash.
- Приложение не сообщило пользователю о проблеме с конфигом. Главное меню загрузилось и доступ к награде не был заблокирован.

**Строки логов, подтверждающие вывод:**
- Начало запроса:
  `12-20 15:07:42.740  6215  6302 D ConfigManager: Requesting remote config, url=https://config.example.com/v1/mobileapp?build=2.15.0`
- Таймаут (первопричина):
  `12-20 15:07:57.745  6215  6302 E ConfigManager: Remote config request failed`
  `12-20 15:07:57.745  6215  6302 E ConfigManager: java.net.SocketTimeoutException: timeout after 15000 ms`
  `12-20 15:07:57.745  6215  6302 E ConfigManager: 	at com.example.mobileapp.network.HttpClient.execute(HttpClient.java:211)`
  `12-20 15:07:57.745  6215  6302 E ConfigManager: 	at com.example.mobileapp.config.ConfigManager.fetchRemote(ConfigManager.java:74)`
- Fallback не сработал:
  `12-20 15:07:57.749  6215  6302 W ConfigManager: Falling back to cached config`
  `12-20 15:07:57.752  6215  6302 W ConfigManager: Cached config not found, using empty config`
- Ошибка парсинга пустого конфига:
  `12-20 15:07:57.760  6215  6302 E ConfigParser: Failed to parse config`
  `12-20 15:07:57.760  6215  6302 E ConfigParser: org.json.JSONException: End of input at character 0 of `
  `12-20 15:07:57.760  6215  6302 E ConfigParser: 	at com.example.mobileapp.config.ConfigParser.parse(ConfigParser.java:38)`
- Отсутствие секции наград:
  `12-20 15:07:57.766  6215  6302 W RewardConfigProvider: Section "daily_rewards" is missing in config, rewardConfig=null`
- Действие пользователя (открытие экрана):
  `12-20 15:08:01.512  6215  6215 I DailyRewardActivity: Opening daily rewards, day=5`
- Crash:
  `12-20 15:08:01.527  6215  6215 E AndroidRuntime: FATAL EXCEPTION: main`
  `12-20 15:08:01.527  6215  6215 E AndroidRuntime: java.lang.NullPointerException: Attempt to invoke virtual method 'java.util.List com.example.mobileapp.config.RewardConfig.getRewardsForDay(int)' on a null object reference`
  `12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.loadRewards(DailyRewardActivity.java:84)`
  `12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.onCreate(DailyRewardActivity.java:52)`
  `12-20 15:08:01.539  6215  6215 I Process : Sending signal. PID: 6215 SIG: 9`
- Контекст (старт приложения, сессия): `12-20 15:07:42.731  6215  6215 I AuthManager: User session restored, userId=<USER_ID>`
- Контекст (главное меню): `12-20 15:07:58.904  6215  6215 I MainMenu: Main menu loaded in 1173 ms`

**Недостающие данные для точного вывода:**
- Причина таймаута запроса конфига: состояние сети на устройстве, доступность и время ответа сервера config.example.com, DNS и прокси. В логах только факт таймаута.
- Почему нет кэшированного конфига: первый запуск, очистка данных или кэш не записывался. В логах нет записей о предыдущих сессиях.
- Воспроизводится ли crash при штатной работе сети. Известен только один запуск.
- Код `DailyRewardActivity.loadRewards` и `RewardConfigProvider`: есть ли значения по умолчанию и проверка на null (строки 52 и 84 приведены только в стек-трейсе).
- Подтверждение, что ограничения устройства (ram_total_mb=2048, heap_max_mb=192) не влияют на ошибку. В логах признаков нехватки памяти нет.
- Частота воспроизведения и затронутые версии и платформы (в логах только build 2.15.0, Android 11, Xiaomi Redmi 9A).

## Проверка Completion Criteria
- Все записи E и W найдены и объединены в одну ошибку: да
- Уникальный ID присвоен: да
- Все поля Output заполнены: да
- Причина подтверждена строками логов: да
- Недостающие данные указаны: да
- Чувствительные данные (имя, email, user_id) в результате отсутствуют: да
