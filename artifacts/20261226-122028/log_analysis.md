# Анализ логов — run_id 20261226-122028

## Краткое описание логов
- Источник: страница Confluence id 5341186 «ADV-002 | Language Switch Crash Log»
- Период: 12-21 10:41:12.207 – 10:41:31.928 (около 19 секунд)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android 11
- Устройство: Xiaomi Redmi 9A, ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные (имя, email, user_id) заменены метками `<USER_NAME>`, `<USER_EMAIL>`, `<USER_ID>` до анализа.
- Всего найдено ошибок: 1 (crash в цепочке с предшествующим warn)

## Список ошибок

### ERR-20261226-122028-01

**Тип:** crash (FATAL EXCEPTION, `java.lang.RuntimeException` / `android.content.res.Resources$NotFoundException`). Первое звено цепочки — warn.

**Шаги пользователя перед ошибкой:**
1. Запуск приложения (`Start proc 6742 ... MainActivity`), build 2.15.0, Android 11, язык интерфейса — en.
2. Сессия пользователя восстановлена (`AuthManager: User session restored, userId=<USER_ID>`).
3. Загружено главное меню (`MainMenu: Main menu loaded in 1825 ms`).
4. Открыт экран настроек (`SettingsActivity: Opening settings`).
5. Язык изменён с en на pl (`Language changed: en -> pl`).
6. Приложение применило локаль pl-PL и пересоздаёт activity (`LocaleManager: Applying locale pl-PL, recreating activity`).
7. Сразу после этого приложение аварийно завершилось (SIG: 9).

**Цепочка событий (по времени):**
1. 10:41:31.770 — смена языка en -> pl.
2. 10:41:31.778 — применение локали pl-PL, пересоздание activity.
3. 10:41:31.902 — warn: отсутствует перевод для ключа `settings_notifications_title` в локали pl.
4. 10:41:31.915 — crash: FATAL EXCEPTION при пересоздании `SettingsActivity`, `Resources$NotFoundException: String resource ID #0x7f1200c4`.
5. 10:41:31.928 — процесс завершён сигналом 9.

**Место сбоя:** контент (отсутствует строковый ресурс/перевод в локали pl). Сбой проявляется в клиентском коде (`SettingsActivity.bindNotificationSection`) при обращении к этому ресурсу. Сервер в цепочке не участвует.

**Предполагаемая причина (предположение, не подтверждённый факт):**
В локали pl нет строки `settings_notifications_title`. После смены языка и пересоздания `SettingsActivity` метод `bindNotificationSection` (SettingsActivity.java:156), вызванный из `onCreate` (SettingsActivity.java:64), запрашивает эту строку через `Resources.getString`. Ресурс не находится, и приложение падает вместо подстановки значения по умолчанию.
Основание: warn о пропущенном переводе стоит за 13 мс до crash. Он относится к ключу `settings_notifications_title`, а стек crash указывает на метод построения секции уведомлений.
Связь между ID `0x7f1200c4` и ключом `settings_notifications_title` в логах напрямую не показана, это вывод по порядку и контексту событий.

**Строки логов, подтверждающие вывод:**
```
12-21 10:41:24.512  6742  6742 I SettingsActivity: Opening settings
12-21 10:41:31.770  6742  6742 I SettingsActivity: Language changed: en -> pl
12-21 10:41:31.778  6742  6742 D LocaleManager: Applying locale pl-PL, recreating activity
12-21 10:41:31.902  6742  6742 W LocaleManager: Missing translation for key settings_notifications_title in locale pl
12-21 10:41:31.915  6742  6742 E AndroidRuntime: FATAL EXCEPTION: main
12-21 10:41:31.915  6742  6742 E AndroidRuntime: java.lang.RuntimeException: Unable to start activity ComponentInfo{com.example.mobileapp/com.example.mobileapp.settings.SettingsActivity}: android.content.res.Resources$NotFoundException: String resource ID #0x7f1200c4
12-21 10:41:31.915  6742  6742 E AndroidRuntime: Caused by: android.content.res.Resources$NotFoundException: String resource ID #0x7f1200c4
12-21 10:41:31.915  6742  6742 E AndroidRuntime: 	at android.content.res.Resources.getString(Resources.java:537)
12-21 10:41:31.915  6742  6742 E AndroidRuntime: 	at com.example.mobileapp.settings.SettingsActivity.bindNotificationSection(SettingsActivity.java:156)
12-21 10:41:31.915  6742  6742 E AndroidRuntime: 	at com.example.mobileapp.settings.SettingsActivity.onCreate(SettingsActivity.java:64)
12-21 10:41:31.928  6742  6742 I Process : Sending signal. PID: 6742 SIG: 9
```

**Недостающие данные для точного вывода:**
- Подтверждение, что ресурс `0x7f1200c4` соответствует ключу `settings_notifications_title` (нужна таблица ресурсов сборки 2.15.0).
- Содержимое ресурсов `strings.xml` для pl и значение по умолчанию (en) для этого ключа.
- Воспроизводится ли crash при смене языка на другие локали (в логах только en -> pl).
- Воспроизводится ли crash на других устройствах и версиях Android (в логах только Xiaomi Redmi 9A, Android 11).
- Зависимость от нехватки памяти исключить нельзя: на устройстве ram_total_mb=2048, heap_max_mb=192. В логах нет признаков OOM, но данных о состоянии памяти нет.
- Фрагмент кода `SettingsActivity.java` вокруг строк 64 и 156 (способ обработки отсутствующей строки).
- Является ли смена языка из настроек единственным способом воспроизведения (например, вход при уже установленном pl).
