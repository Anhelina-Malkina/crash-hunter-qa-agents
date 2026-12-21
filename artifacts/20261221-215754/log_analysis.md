# Анализ логов — run_id 20261221-215754

## Краткое описание логов
- Источник: Confluence, pageId 4816900, страница «EVC-004 | Config Error Chain Log»
- Период: 12-20 15:07:42.118 — 12-20 15:08:01.539 (год в логах не указан)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=11
- Устройство: Xiaomi Redmi 9A, ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные (user_id, имя, email) заменены метками `<USER_ID>`, `<USER_NAME>`, `<USER_EMAIL>` до анализа.
- Найдено ошибок: 1 (цепочка: сетевой сбой → пустой конфиг → ошибка парсинга → rewardConfig=null → crash). Записи crash, error и warn объединены в одну ошибку, потому что одно событие вызывает следующее.

## Список ошибок

### ERR-20261221-215754-01

**Тип:** crash (FATAL EXCEPTION, `java.lang.NullPointerException`). Первопричина — error (`SocketTimeoutException`). Промежуточные звенья — error и warn.

**Шаги пользователя перед ошибкой** (восстановлены по логам):
1. Пользователь запускает приложение (build 2.15.0, Android 11). Сессия пользователя `<USER_ID>` восстановлена автоматически (`AuthManager: User session restored`).
2. Приложение запрашивает удалённый конфиг. Ответа нет 15 секунд, запрос завершается по таймауту.
3. Приложение переключается на кэш. Кэшированного конфига нет, поэтому используется пустой конфиг.
4. Главное меню загружается за 1173 мс. Пользователь не видит ошибок.
5. Пользователь открывает экран ежедневных наград (день 5, `Opening daily rewards, day=5`).
6. Приложение падает (crash) примерно через 15 мс после открытия экрана. Процесс завершается сигналом SIG: 9.

**Место сбоя:** клиент.
- Падение происходит в `DailyRewardActivity.loadRewards` (клиентский код), который обращается к `rewardConfig` без проверки на null.
- Исходная проблема — недоступность или медленный ответ сервера конфигурации `config.example.com`. Это внешний триггер, а не подтверждённая ошибка сервера (см. недостающие данные).
- Ошибка контента не подтверждена: конфиг не получен вообще, поэтому проверить, есть ли в нём секция `daily_rewards`, нельзя.

**Предполагаемая причина** (это предположение, не подтверждённый факт):
Хронология цепочки:
1. Запрос удалённого конфига завершился `SocketTimeoutException` (15000 мс).
2. Кэшированного конфига нет, поэтому использован пустой конфиг.
3. Парсер получил пустую строку и выбросил `JSONException: End of input at character 0`.
4. В `RewardConfigProvider` нет секции `daily_rewards`, поэтому `rewardConfig=null`.
5. `DailyRewardActivity.loadRewards` вызывает `rewardConfig.getRewardsForDay(int)` на null-объекте и падает с `NullPointerException`.

Корневые дефекты, которые следуют из логов (тоже предположение):
- Нет защиты от `rewardConfig == null` в `DailyRewardActivity.loadRewards` (DailyRewardActivity.java:84).
- Приложение не имеет дефолтного конфига или кэша для первого запуска или запуска без сети.
- Пустой конфиг передаётся в парсер, и тот падает на пустой строке.
- Пользователю не показывается сообщение об ошибке до самого падения.

Альтернативных причин в логах нет: все строки согласуются с одной цепочкой.

**Строки логов, подтверждающие вывод:**

Контекст:
```
12-20 15:07:42.118  6215  6215 I MobileApp: user_id=<USER_ID> name="<USER_NAME>" email=<USER_EMAIL> app=com.example.mobileapp build=2.15.0 platform=Android os=11 device="Xiaomi Redmi 9A" ram_total_mb=2048 heap_max_mb=192
12-20 15:07:42.731  6215  6215 I AuthManager: User session restored, userId=<USER_ID>
```

Звено 1 — таймаут запроса конфига (первопричина):
```
12-20 15:07:42.740  6215  6302 D ConfigManager: Requesting remote config, url=https://config.example.com/v1/mobileapp?build=2.15.0
12-20 15:07:57.745  6215  6302 E ConfigManager: Remote config request failed
12-20 15:07:57.745  6215  6302 E ConfigManager: java.net.SocketTimeoutException: timeout after 15000 ms
12-20 15:07:57.745  6215  6302 E ConfigManager: 	at com.example.mobileapp.network.HttpClient.execute(HttpClient.java:211)
12-20 15:07:57.745  6215  6302 E ConfigManager: 	at com.example.mobileapp.config.ConfigManager.fetchRemote(ConfigManager.java:74)
```

Звено 2 — нет кэша, используется пустой конфиг:
```
12-20 15:07:57.749  6215  6302 W ConfigManager: Falling back to cached config
12-20 15:07:57.752  6215  6302 W ConfigManager: Cached config not found, using empty config
```

Звено 3 — ошибка парсинга пустого конфига:
```
12-20 15:07:57.760  6215  6302 E ConfigParser: Failed to parse config
12-20 15:07:57.760  6215  6302 E ConfigParser: org.json.JSONException: End of input at character 0 of 
12-20 15:07:57.760  6215  6302 E ConfigParser: 	at org.json.JSONTokener.syntaxError(JSONTokener.java:460)
12-20 15:07:57.760  6215  6302 E ConfigParser: 	at org.json.JSONTokener.nextValue(JSONTokener.java:101)
12-20 15:07:57.760  6215  6302 E ConfigParser: 	at com.example.mobileapp.config.ConfigParser.parse(ConfigParser.java:38)
```

Звено 4 — отсутствует секция наград:
```
12-20 15:07:57.766  6215  6302 W RewardConfigProvider: Section "daily_rewards" is missing in config, rewardConfig=null
```

Между звеньями (приложение продолжает работу без видимых ошибок):
```
12-20 15:07:58.904  6215  6215 I MainMenu: Main menu loaded in 1173 ms
12-20 15:08:01.512  6215  6215 I DailyRewardActivity: Opening daily rewards, day=5
```

Звено 5 — crash:
```
12-20 15:08:01.527  6215  6215 E AndroidRuntime: FATAL EXCEPTION: main
12-20 15:08:01.527  6215  6215 E AndroidRuntime: Process: com.example.mobileapp, PID: 6215
12-20 15:08:01.527  6215  6215 E AndroidRuntime: java.lang.NullPointerException: Attempt to invoke virtual method 'java.util.List com.example.mobileapp.config.RewardConfig.getRewardsForDay(int)' on a null object reference
12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.loadRewards(DailyRewardActivity.java:84)
12-20 15:08:01.527  6215  6215 E AndroidRuntime: 	at com.example.mobileapp.rewards.DailyRewardActivity.onCreate(DailyRewardActivity.java:52)
12-20 15:08:01.539  6215  6215 I Process : Sending signal. PID: 6215 SIG: 9
```
(Остальные строки стектрейса — `android.app.Activity.performCreate`, `ActivityThread.*`, `Handler.dispatchMessage`, `Looper.loop` — это системные фреймы, они не добавляют информации.)

**Недостающие данные для точного вывода:**
- Серверные логи или статус `config.example.com` на 12-20 ~15:07:42. Не видно, почему запрос не вернул ответ: сервер недоступен, сеть пользователя, DNS, блокировка.
- Состояние сети на устройстве (тип соединения, наличие интернета) в момент запроса.
- Это первый запуск после установки или обновления, или кэш был очищен? В логах не видно, существовал ли кэш раньше.
- Исходный код `DailyRewardActivity.java:84` и `RewardConfigProvider`. Нет данных, есть ли там проверка на null.
- Как выглядит корректный ответ конфига и содержит ли он секцию `daily_rewards` при успешной загрузке. Поэтому нельзя сказать, возможна ли такая же ошибка при успешно загруженном конфиге без этой секции.
- Воспроизводимость: повторяется ли падение при каждом запуске без сети или без кэша. В логах один случай.
- Период логов указан без года, версия backend неизвестна.
- Кроме `Xiaomi Redmi 9A` (RAM 2 ГБ, heap_max 192 МБ), данных о других устройствах нет. Связь с ограниченной памятью в логах не подтверждена и не предполагается.

## Проверка по Completion Criteria
- Все записи уровня crash, error, warn найдены и объединены в одну ошибку; записей exception вне этой цепочки нет.
- ID уникален: ERR-20261221-215754-01.
- Все поля раздела Output заполнены.
- Причина подтверждена строками логов.
- Недостающие данные перечислены.
- Чувствительные данные (user_id, имя, email) заменены метками.
