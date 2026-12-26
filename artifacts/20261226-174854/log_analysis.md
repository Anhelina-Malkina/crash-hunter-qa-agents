# Анализ логов — run_id 20261226-174854

## Краткое описание логов
- Источник: страница Confluence 5341186 «ADV-002 | Language Switch Crash Log»
- Период: 12-21 10:41:12.207 – 10:41:31.928 (логи без года)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=11, device="Xiaomi Redmi 9A", ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные (имя, email, user_id) заменены метками `<USER_NAME>`, `<EMAIL>`, `<USER_ID>` до анализа
- Найдено записей уровня crash/error/exception/warn: 1 warn + 1 FATAL EXCEPTION (стек из строк E). Они объединены в одну ошибку.
- Всего ошибок: 1

## Список ошибок

### ERR-20261226-174854-01

**Тип:** crash (FATAL EXCEPTION, `java.lang.RuntimeException` с причиной `android.content.res.Resources$NotFoundException`); предшествующее предупреждение — warn

**Шаги пользователя перед ошибкой (восстановлены по логам):**
1. Запуск приложения (`Start proc 6742 ... for activity com.example.mobileapp/.MainActivity`)
2. Сессия пользователя восстановлена автоматически (`User session restored, userId=<USER_ID>`)
3. Главное меню загружено (`Main menu loaded in 1825 ms`)
4. Открыт экран настроек (`Opening settings`)
5. Язык изменён с en на pl (`Language changed: en -> pl`)
6. Приложение применило локаль и пересоздаёт activity (`Applying locale pl-PL, recreating activity`)
7. Crash при пересоздании `SettingsActivity`

**Место сбоя:** клиент (Android-приложение, `SettingsActivity`); контент (строковые ресурсы/переводы для локали pl) — вероятный фактор. Сервер в логах не фигурирует.

**Цепочка событий (в порядке времени):**
1. 10:41:31.770 — смена языка en -> pl
2. 10:41:31.778 — применение локали pl-PL, пересоздание activity
3. 10:41:31.902 — warn: отсутствует перевод ключа `settings_notifications_title` для pl
4. 10:41:31.915 — FATAL EXCEPTION: не найден строковый ресурс `#0x7f1200c4` при `SettingsActivity.bindNotificationSection(SettingsActivity.java:156)` из `SettingsActivity.onCreate(SettingsActivity.java:64)`
5. 10:41:31.928 — процесс убит (`SIG: 9`)

**Предполагаемая причина (предположение, не подтверждённый факт):**
Для локали pl отсутствует перевод строки `settings_notifications_title`. При пересоздании `SettingsActivity` метод `bindNotificationSection` запрашивает строковый ресурс через `Resources.getString`, ресурс не найден, возникает `Resources$NotFoundException`, не обработанный в приложении, и процесс падает. Связь предупреждения о ключе `settings_notifications_title` с ресурсом `#0x7f1200c4` выведена по близости во времени и контексту. В логах она напрямую не подтверждена.

**Строки логов, подтверждающие вывод:**
```
12-21 10:41:24.512  6742  6742 I SettingsActivity: Opening settings
12-21 10:41:31.770  6742  6742 I SettingsActivity: Language changed: en -> pl
12-21 10:41:31.778  6742  6742 D LocaleManager: Applying locale pl-PL, recreating activity
12-21 10:41:31.902  6742  6742 W LocaleManager: Missing translation for key settings_notifications_title in locale pl
12-21 10:41:31.915  6742  6742 E AndroidRuntime: FATAL EXCEPTION: main
12-21 10:41:31.915  6742  6742 E AndroidRuntime: java.lang.RuntimeException: Unable to start activity ComponentInfo{com.example.mobileapp/com.example.mobileapp.settings.SettingsActivity}: android.content.res.Resources$NotFoundException: String resource ID #0x7f1200c4
12-21 10:41:31.915  6742  6742 E AndroidRuntime: Caused by: android.content.res.Resources$NotFoundException: String resource ID #0x7f1200c4
12-21 10:41:31.915  6742  6742 E AndroidRuntime: \tat android.content.res.Resources.getString(Resources.java:537)
12-21 10:41:31.915  6742  6742 E AndroidRuntime: \tat com.example.mobileapp.settings.SettingsActivity.bindNotificationSection(SettingsActivity.java:156)
12-21 10:41:31.915  6742  6742 E AndroidRuntime: \tat com.example.mobileapp.settings.SettingsActivity.onCreate(SettingsActivity.java:64)
12-21 10:41:31.928  6742  6742 I Process : Sending signal. PID: 6742 SIG: 9
```

**Недостающие данные для точного вывода:**
- Соответствие ресурса `#0x7f1200c4` ключу `settings_notifications_title` (таблица ресурсов/R.java сборки 2.15.0)
- Содержимое `strings.xml` для локали pl и наличие default-ресурса для этого ключа
- Воспроизводится ли crash для других языков или только для pl; воспроизводится ли при холодном запуске сразу с локалью pl
- Исходный код `SettingsActivity.java` строки 64 и 156 (обращение к ресурсу)
- Строки стека `... 6 more` (в логе обрезаны)
