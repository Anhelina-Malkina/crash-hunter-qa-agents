# Task Design — run_id 20261221-220516

Режим: подготовка выполнена; публикация выполнена (см. раздел «Результаты публикации»)
Jira project: TMS
Источник: artifacts/20261221-220516/log_analysis.md

## Результаты поиска похожих задач в Jira (TMS)
Поиск по: `settings_notifications_title`, `SettingsActivity`, `NotFoundException`, ID ошибки `ERR-20261221-220516-01`, слова language/язык/locale/перевод/польск/Settings/crash.
Задач с той же ошибкой не найдено. Просмотрены только нерелевантные краши по другой функциональности (TMS-6, TMS-15, TMS-29, TMS-31, TMS-33). Дублей и похожих задач нет.

## Сводка
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Список задач (сортировка по Severity: Blocker → Critical → Major → Minor)

### 1. Новый баг-репорт — Severity: Critical

- **ID ошибки:** ERR-20261221-220516-01
- **Summary:** [Android 2.15.0] Краш приложения (Resources$NotFoundException в SettingsActivity.bindNotificationSection) при смене языка en -> pl в настройках: нет перевода settings_notifications_title [ERR-20261221-220516-01]
- **Precondition:** Android 11, Xiaomi Redmi 9A, приложение com.example.mobileapp build 2.15.0; пользователь авторизован (сессия восстановлена); язык приложения en; открыт экран настроек (SettingsActivity).
- **Steps:**
  1. Запустить приложение (сессия пользователя восстанавливается, загружается главное меню)
  2. Открыть экран настроек
  3. Изменить язык с en на pl

  Шаги получены из логов одного запуска; воспроизводимость на других устройствах, версиях Android и при смене на другие языки неизвестна.
- **Actual result:** После смены языка на pl приложение применяет локаль pl-PL и пересоздаёт SettingsActivity. При этом выбрасывается `Resources$NotFoundException: String resource ID #0x7f1200c4` в `bindNotificationSection` (SettingsActivity.java:156, вызван из `onCreate`, SettingsActivity.java:64), оборачивается в `RuntimeException: Unable to start activity`, процесс завершается (SIG: 9). За 13 мс до краша в логе есть warn `Missing translation for key settings_notifications_title in locale pl`. Вероятная причина (предположение, напрямую в логах не подтверждено): отсутствует перевод/ресурс `settings_notifications_title` для локали pl, а fallback на локаль по умолчанию не сработал; связь ключа с ID `0x7f1200c4` в логах не показана.
- **Фрагмент лога:**
```
12-21 10:41:31.770  6742  6742 I SettingsActivity: Language changed: en -> pl
12-21 10:41:31.778  6742  6742 D LocaleManager: Applying locale pl-PL, recreating activity
12-21 10:41:31.902  6742  6742 W LocaleManager: Missing translation for key settings_notifications_title in locale pl
12-21 10:41:31.915  6742  6742 E AndroidRuntime: FATAL EXCEPTION: main
12-21 10:41:31.915  6742  6742 E AndroidRuntime: java.lang.RuntimeException: Unable to start activity ComponentInfo{com.example.mobileapp/com.example.mobileapp.settings.SettingsActivity}: android.content.res.Resources$NotFoundException: String resource ID #0x7f1200c4
12-21 10:41:31.915  6742  6742 E AndroidRuntime: Caused by: android.content.res.Resources$NotFoundException: String resource ID #0x7f1200c4
12-21 10:41:31.915  6742  6742 E AndroidRuntime: 	at com.example.mobileapp.settings.SettingsActivity.bindNotificationSection(SettingsActivity.java:156)
12-21 10:41:31.915  6742  6742 E AndroidRuntime: 	at com.example.mobileapp.settings.SettingsActivity.onCreate(SettingsActivity.java:64)
12-21 10:41:31.928  6742  6742 I Process : Sending signal. PID: 6742 SIG: 9
```
- **Expected result:** Требует уточнения. Из логов следует только, что приложение не должно падать при смене языка; ожидаемое поведение при отсутствии перевода (fallback на en или иное) не определено.
- **Блокер для пользователя:** Да, для сценария смены языка на pl: приложение аварийно завершается, и пользователь не может выбрать польский язык. Поведение при повторном запуске приложения после краша (с локалью pl) в логах отсутствует, поэтому блокировка дальнейшей работы с приложением не известна.
- **Severity:** Critical. Краш (FATAL EXCEPTION, процесс убит) в штатном пользовательском сценарии смены языка в настройках, пользователь теряет текущую сессию приложения и не может использовать польскую локализацию. Не Blocker: данных о том, что приложение остаётся неработоспособным после перезапуска, нет; не подтверждено, что затронуты все языки или все пользователи.
- **Priority:** заполняет QA
- **Environment:** Android 11, Xiaomi Redmi 9A (ram_total_mb=2048, heap_max_mb=192), com.example.mobileapp build 2.15.0; окружение (prod/test) в логах не указано
- **Attachments:** заполняет QA
- **Assign:** QA team

## Комментарии в существующие задачи
Нет.

## Спорные случаи (требуют решения человека)
Нет. Неполные данные (маппинг ID ресурса, содержимое values-pl, воспроизводимость на других языках и устройствах, поведение после перезапуска) спорным случаем не являются и перечислены в log_analysis.md как недостающие данные.

## Результаты публикации
Режим публикации выполнен. Проверка идемпотентности перед созданием: JQL-поиск в TMS по ID ошибки `ERR-20261221-220516-01`, `settings_notifications_title`, `SettingsActivity`, `NotFoundException`, `bindNotificationSection` — совпадений нет.

### Созданные задачи
| Номер | Ссылка | Название | Severity | ID ошибки |
|---|---|---|---|---|
| TMS-34 | https://malkinaqai.atlassian.net/browse/TMS-34 | [Android 2.15.0] Краш приложения (Resources$NotFoundException в SettingsActivity.bindNotificationSection) при смене языка en -> pl в настройках: нет перевода settings_notifications_title [ERR-20261221-220516-01] | Critical | ERR-20261221-220516-01 |

Тип задачи: Bug. Подтверждено Jira (ключ TMS-34, статус «К выполнению»).
Примечания: Priority в Jira получил значение по умолчанию Medium (заполняет QA); Severity, Assign (QA team) и Attachments указаны в описании задачи, assignee не назначен (QA team не является конкретным пользователем).

### Комментарии в существующие задачи
Не добавлялись (в плане комментариев не было).

### Спорные случаи
Не публиковались (спорных случаев нет).
