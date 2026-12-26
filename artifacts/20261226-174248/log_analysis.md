# Анализ логов — run_id 20261226-174248

## Краткое описание логов
- Источник: страница Confluence «EVC-004 | Config Error Chain Log» (pageId 4816900)
- Период: 12-20 15:07:42.118 – 15:08:01.539 (год в логах не указан)
- Приложение: com.example.mobileapp, build 2.15.0, platform Android, os 11
- Устройство: Xiaomi Redmi 9A, ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные (имя, email, user_id) заменены метками до анализа: `<USER_NAME>`, `<EMAIL>`, `<USER_ID>`
- Найдено ошибок: 1 (цепочка из нескольких записей объединена в одну ошибку)

## Список ошибок

### ERR-20261226-174248-01

**Тип:** crash (FATAL EXCEPTION, `java.lang.NullPointerException`, процесс завершён сигналом SIG: 9). В цепочке также есть записи error и warn.

**Шаги пользователя перед ошибкой:**
1. Пользователь запускает приложение. Сессия восстановлена автоматически (`AuthManager: User session restored`).
2. Приложение запрашивает remote config и не получает ответ в течение 15 секунд. Это происходит в фоне, без действий пользователя.
3. Главное меню загружается за 1173 ms.
4. Пользователь открывает экран ежедневных наград (`DailyRewardActivity`, day=5).
5. Приложение падает при открытии экрана.

Состояние перед сбоем: remote config не загружен, кэшированного config нет, config пустой.

**Место сбоя:** клиент. Падение происходит в коде приложения: нет обработки `null` для `rewardConfig`.
Первое звено цепочки (таймаут запроса config) относится к сети или серверу. По логам нельзя определить, что именно: сеть устройства или сервер config.

**Предполагаемая причина (предположение, не подтверждённый факт):**
Цепочка событий в порядке времени:
1. Запрос remote config завершился `SocketTimeoutException` через 15000 ms.
2. Fallback на кэш не сработал: кэшированного config нет, используется пустой config.
3. Парсер пытается разобрать пустой config и выбрасывает `JSONException: End of input at character 0`.
4. Секция `daily_rewards` отсутствует, поэтому `rewardConfig=null`.
5. `DailyRewardActivity.loadRewards` вызывает `getRewardsForDay` на `null`, возникает `NullPointerException`, приложение падает.

Первопричина — недоступность remote config при первом запуске без кэша. Прямая причина падения — отсутствие проверки на `null` и отсутствие безопасного значения по умолчанию для `rewardConfig` в `DailyRewardActivity.loadRewards`. Это вывод из последовательности записей, прямого подтверждения связи между ними в логах нет.

**Строки логов, подтверждающие вывод (по звеньям цепочки):**

Звено 1 — таймаут запроса config:
```
12-20 15:07:42.740  6215  6302 D ConfigManager: Requesting remote config, url=https://config.example.com/v1/mobileapp?build=2.15.0
12-20 15:07:57.745  6215  6302 E ConfigManager: Remote config request failed
12-20 15:07:57.745  6215  6302 E ConfigManager: java.net.SocketTimeoutException: timeout after 15000 ms
12-20 15:07:57.745  6215  6302 E ConfigManager: 	at com.example.mobileapp.network.HttpClient.execute(HttpClient.java:211)
12-20 15:07:57.745  6215  6302 E ConfigManager: 	at com.example.mobileapp.config.ConfigManager.fetchRemote(ConfigManager.java:74)
```

Звено 2 — нет кэша, используется пустой config:
```
12-20 15:07:57.749  6215  6302 W ConfigManager: Falling back to cached config
12-20 15:07:57.752  6215  6302 W ConfigManager: Cached config not found, using empty config
```

Звено 3 — ошибка разбора config:
```
12-20 15:07:57.760  6215  6302 E ConfigParser: Failed to parse config
12-20 15:07:57.760  6215  6302 E ConfigParser: org.json.JSONException: End of input at character 0 of 
12-20 15:07:57.760  6215  6302 E ConfigParser: 	at com.example.mobileapp.config.ConfigParser.parse(ConfigParser.java:38)
```

Звено 4 — отсутствует секция наград:
```
12-20 15:07:57.766  6215  6302 W RewardConfigProvider: Section "daily_rewards" is missing in config, rewardConfig=null
```

Звено 5 — открытие экрана и падение:
```
12-20 15:08:01.512  6215  6215 I DailyRewardActivity: Opening daily rewards, day=5
12-20 15:08:01.527  6215  6215 E AndroidRuntime: FATAL EXCEPTION: main
12-20 15:08:01.527  6215  6215 E AndroidRuntime: java.lang.NullPointerException: Attempt to invoke virtual method 'java.util.List com.example.mobileapp.config.RewardConfig.getRewardsForDay(int)' on a null object reference
12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.loadRewards(DailyRewardActivity.java:84)
12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.onCreate(DailyRewardActivity.java:52)
12-20 15:08:01.539  6215  6215 I Process : Sending signal. PID: 6215 SIG: 9
```

**Недостающие данные для точного вывода:**
- Причина таймаута запроса config: недоступность сети на устройстве или проблема на стороне сервера config. В логах нет статуса сети, ответа сервера или серверных логов.
- Это первый запуск или кэш был очищен ранее. В логах нет сведений о предыдущих запусках и о состоянии кэша.
- Точное содержимое пустого config, который передан в парсер. В логе строка после `of ` пустая.
- Код `DailyRewardActivity.loadRewards` и `RewardConfigProvider`. Без него нельзя подтвердить, что падение вызвано только отсутствием проверки на `null`.
- Воспроизводится ли падение стабильно: в логах один случай.
- Условия сети в момент запроса (тип подключения, качество связи).

## Итог
- Найдено ошибок: 1
- ID: ERR-20261226-174248-01
