# Task design — run_id 20261226-174854

Режим: подготовка (в Jira ничего не создано). Jira project key: TMS.

## Итог подготовки
- Ошибок в log_analysis.md: 1
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Результаты поиска дублей в Jira (только поиск)
Запросы по проекту TMS: `SettingsActivity`, `Resources$NotFoundException`, `bindNotificationSection`, `settings_notifications_title`, `ERR-20261226-174854-01`, а также по словам crash / FATAL / язык / перевод / locale / Settings.
- Задач с той же ошибкой (SettingsActivity, `Resources$NotFoundException`, смена языка на pl, `settings_notifications_title`) не найдено.
- Просмотрены похожие по теме crash-задачи, это другие ошибки (другие экраны и исключения), не дубли: TMS-72, TMS-71, TMS-70, TMS-68, TMS-66, TMS-6, TMS-7, TMS-12.

## Баг-репорты (отсортированы по Severity: Blocker → Critical → Major → Minor)

### 1. ERR-20261226-174854-01 — Critical

- **ID ошибки:** ERR-20261226-174854-01
- **Summary:** [ERR-20261226-174854-01] Android: crash (Resources$NotFoundException) в SettingsActivity.bindNotificationSection при смене языка en -> pl в настройках (пересоздание activity), отсутствует перевод settings_notifications_title для pl
- **Issue type:** Bug
- **Precondition:** Пользователь авторизован (сессия восстановлена автоматически при запуске). Исходный язык приложения — en. Наличие или отсутствие перевода `settings_notifications_title` для pl в сборке подтверждено только косвенно (warn в логе).
- **Steps:** Неизвестны. Из логов восстановлена только последовательность пользователя:
  1. Запустить приложение (`MainActivity`).
  2. Сессия пользователя восстанавливается автоматически.
  3. Главное меню загружается (1825 мс).
  4. Открыть экран настроек (`Opening settings`).
  5. Изменить язык с en на pl (`Language changed: en -> pl`).
  6. Приложение применяет локаль pl-PL и пересоздаёт activity.

  Стабильность воспроизведения не установлена. Воспроизводимость для других языков и при холодном запуске с локалью pl неизвестна.
- **Actual result:** После смены языка en -> pl `LocaleManager` применяет локаль pl-PL и пересоздаёт activity. До падения в логе есть предупреждение `Missing translation for key settings_notifications_title in locale pl`. При пересоздании `SettingsActivity.onCreate` (SettingsActivity.java:64) вызывается `bindNotificationSection` (SettingsActivity.java:156), `Resources.getString` бросает `Resources$NotFoundException: String resource ID #0x7f1200c4`. Исключение не обработано, `RuntimeException: Unable to start activity`, процесс завершается (SIG: 9). Причина не установлена. Предположение (не подтверждённый факт): для локали pl отсутствует перевод `settings_notifications_title`, и код запрашивает строку без fallback. Связь ключа с ресурсом `#0x7f1200c4` выведена по близости во времени и в логах напрямую не подтверждена. Другие варианты не исключены: проблема в таблице ресурсов сборки или в отсутствии default-ресурса.
- **Фрагмент лога:**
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
  Строки приведены из log_analysis.md. Стек в исходном логе обрезан (`... 6 more`).
- **Expected result:** Требует уточнения. Из логов следует только, что приложение не должно аварийно завершаться при смене языка на pl. Ожидаемое поведение при отсутствии перевода (fallback на default-строку, сообщение пользователю) в логах не определено.
- **Блокер для пользователя:** Да, для зафиксированного сценария. После смены языка на pl приложение аварийно завершилось (SIG: 9), и экран настроек не открылся. Из логов не видно, откроются ли настройки после перезапуска, и применится ли язык pl. Охват (другие языки, билды, устройства) не определён.
- **Severity:** Critical. Crash приложения при смене языка в настройках: процесс завершается (SIG: 9), пользователь теряет текущую сессию и не может завершить смену языка в зафиксированном сценарии. Охват не подтверждён: в логах один билд, одно устройство и один язык (pl). Поэтому Blocker не выставлен.
- **Priority:** заполняет QA
- **Environment:** Android 11, устройство Xiaomi Redmi 9A (RAM 2048 MB, heap max 192 MB), приложение com.example.mobileapp, build 2.15.0. Окружение (prod/stage) в логах не указано.
- **Attachments:** заполняет QA
- **Assign:** QA team

## Комментарии в существующие задачи
Нет.

## Спорные случаи (требуют решения человека)
Нет. Похожих задач, которые нельзя однозначно сопоставить с ошибкой, не найдено.

## Результаты публикации
Режим публикации выполнен. Перед созданием проведён повторный поиск по `ERR-20261226-174854-01` в TMS: задачи не существовало. Создание подтверждено Jira (проверка через getJiraIssue).

### Созданные задачи
| ID ошибки | Номер | Ссылка | Название |
|---|---|---|---|
| ERR-20261226-174854-01 | TMS-73 | https://malkinaqai.atlassian.net/browse/TMS-73 | [ERR-20261226-174854-01] Android: crash (Resources$NotFoundException) в SettingsActivity.bindNotificationSection при смене языка en -> pl в настройках (пересоздание activity), отсутствует перевод settings_notifications_title для pl |

Примечание: поле Assign (QA team) указано в описании задачи. Исполнитель в Jira не назначался, так как в инструкции нет данных об accountId. Priority и Attachments оставлены QA.

### Задачи с добавленным комментарием
Нет.
