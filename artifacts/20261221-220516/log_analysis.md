# Анализ логов — run_id 20261221-220516

## Краткое описание логов
- Источник: страница Confluence "ADV-002 | Language Switch Crash Log" (id 5341186)
- Период: 12-21, 10:41:12.207 – 10:41:31.928 (время устройства, часовой пояс в логах не указан)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=11
- Устройство: Xiaomi Redmi 9A, ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные заменены метками до анализа: `<USER_ID>`, `<USER_NAME>`, `<USER_EMAIL>`
- Найдено записей уровня warn/error/crash: 1 запись W + блок FATAL EXCEPTION (E). Они объединены в одну ошибку (цепочка).
- Всего найдено ошибок: 1

## Список ошибок

### ERR-20261221-220516-01

**Тип:** crash (FATAL EXCEPTION в главном потоке; предшествующий warn)

**Шаги пользователя перед ошибкой:**
1. Запуск приложения (`Start proc 6742 ... MainActivity`, 10:41:12.207)
2. Восстановлена сессия пользователя (`User session restored, userId=<USER_ID>`, 10:41:13.301)
3. Загружено главное меню (`Main menu loaded in 1825 ms`, 10:41:15.126)
4. Открыт экран настроек (`SettingsActivity: Opening settings`, 10:41:24.512)
5. Изменён язык en -> pl (`Language changed: en -> pl`, 10:41:31.770)
6. Приложение применило локаль и пересоздаёт activity (`Applying locale pl-PL, recreating activity`, 10:41:31.778)
7. Приложение аварийно завершилось (SIG: 9, 10:41:31.928)

**Место сбоя:** контент (отсутствует строковый ресурс / перевод для локали pl) с проявлением на клиенте (SettingsActivity не обрабатывает отсутствие ресурса и падает при пересоздании). Серверные записи в логах отсутствуют.

**Цепочка (первопричина → последствия, по времени):**
1. (первопричина, warn) отсутствует перевод ключа `settings_notifications_title` для локали pl
2. (error) при пересоздании SettingsActivity вызов `Resources.getString` в `bindNotificationSection` бросает `Resources$NotFoundException: String resource ID #0x7f1200c4`
3. (crash) `RuntimeException: Unable to start activity ...SettingsActivity` → FATAL EXCEPTION, процесс убит (SIG: 9)

**Предполагаемая причина (предположение, не подтверждённый факт):**
При смене языка на польский (pl) для ключа `settings_notifications_title` нет перевода/ресурса в локали pl. При пересоздании SettingsActivity `bindNotificationSection` (SettingsActivity.java:156), вызванный из `onCreate` (SettingsActivity.java:64), запрашивает эту строку, ресурс не находится, возникает необработанное исключение, приложение падает. Связь между ключом `settings_notifications_title` и ID `0x7f1200c4` напрямую в логах не показана — это вывод по времени (warn за 13 мс до краша) и контексту.

**Строки логов, подтверждающие вывод:**
```
12-21 10:41:24.512  6742  6742 I SettingsActivity: Opening settings
12-21 10:41:31.770  6742  6742 I SettingsActivity: Language changed: en -> pl
12-21 10:41:31.778  6742  6742 D LocaleManager: Applying locale pl-PL, recreating activity
12-21 10:41:31.902  6742  6742 W LocaleManager: Missing translation for key settings_notifications_title in locale pl
12-21 10:41:31.915  6742  6742 E AndroidRuntime: FATAL EXCEPTION: main
12-21 10:41:31.915  6742  6742 E AndroidRuntime: java.lang.RuntimeException: Unable to start activity ComponentInfo{com.example.mobileapp/com.example.mobileapp.settings.SettingsActivity}: android.content.res.Resources$NotFoundException: String resource ID #0x7f1200c4
12-21 10:41:31.915  6742  6742 E AndroidRuntime: Caused by: android.content.res.Resources$NotFoundException: String resource ID #0x7f1200c4
12-21 10:41:31.915  6742  6742 E AndroidRuntime: \tat com.example.mobileapp.settings.SettingsActivity.bindNotificationSection(SettingsActivity.java:156)
12-21 10:41:31.915  6742  6742 E AndroidRuntime: \tat com.example.mobileapp.settings.SettingsActivity.onCreate(SettingsActivity.java:64)
12-21 10:41:31.928  6742  6742 I Process : Sending signal. PID: 6742 SIG: 9
```

**Недостающие данные для точного вывода:**
- Подтверждение, что ID ресурса `0x7f1200c4` соответствует ключу `settings_notifications_title` (маппинг ресурсов билда 2.15.0)
- Содержимое файлов строк для локали pl (`values-pl`) в билде 2.15.0: отсутствует только этот ключ или есть другие
- Воспроизводится ли падение при смене на другие языки, и на других устройствах/версиях Android
- Почему при отсутствии перевода не сработал fallback на локаль по умолчанию (en)
- Поведение при повторном запуске приложения после краша (с локалью pl)
- Не логируются другие пропущенные переводы для pl: неизвестно, есть ли ещё отсутствующие ключи на этом экране

## Итог
- Количество ошибок: 1
- ID: ERR-20261221-220516-01
