# Task design — run_id 20261226-122028

Режим: подготовка выполнена, публикация выполнена (см. «Результат публикации»)
Входной артефакт: artifacts/20261226-122028/log_analysis.md
Jira project key: TMS

## Результаты поиска дублей в Jira (только поиск)
Запросы JQL в проекте TMS, результат — 0 задач по каждому:
1. `project = TMS AND text ~ "ERR-20261226-122028-01"`
2. `project = TMS AND (text ~ "settings_notifications_title" OR text ~ "SettingsActivity" OR text ~ "Resources$NotFoundException")`
3. `project = TMS AND text ~ "language" AND (text ~ "crash" OR text ~ "pl")`

Похожих задач не найдено, поэтому по ошибке готовится новый баг-репорт.

## Сводка
| ID ошибки | Решение | Severity |
|---|---|---|
| ERR-20261226-122028-01 | Новый баг-репорт | Critical |

- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Баг-репорты (отсортированы по Severity)

### 1. [Critical] ERR-20261226-122028-01

- **ID ошибки:** ERR-20261226-122028-01
- **Summary:** [ERR-20261226-122028-01] Crash приложения (Resources$NotFoundException) при смене языка en -> pl в настройках: SettingsActivity не пересоздаётся (Android 11, build 2.15.0)
- **Precondition:**
  - Приложение com.example.mobileapp build 2.15.0 установлено на Android 11 (в логах: Xiaomi Redmi 9A)
  - Пользователь авторизован (сессия восстановлена)
  - Язык интерфейса — en
- **Steps:** (воспроизведены из хода событий в логах, самостоятельно не перепроверялись)
  1. Запустить приложение и дождаться загрузки главного меню
  2. Открыть экран настроек (SettingsActivity)
  3. Сменить язык с en на pl
  4. Приложение применяет локаль pl-PL и пересоздаёт activity

  Воспроизводимость и другие способы воспроизведения (другие локали, вход при уже установленном pl) — неизвестны.
- **Actual result:**
  Сразу после смены языка en -> pl приложение аварийно завершается: FATAL EXCEPTION `java.lang.RuntimeException: Unable to start activity ... SettingsActivity`, Caused by `android.content.res.Resources$NotFoundException: String resource ID #0x7f1200c4`. Процесс завершён сигналом 9.
  Причина ошибки не установлена. Предположение (не подтверждённый факт): в локали pl нет строки `settings_notifications_title` (за 13 мс до crash есть warn о пропущенном переводе). При пересоздании `SettingsActivity` метод `bindNotificationSection` (SettingsActivity.java:156), вызванный из `onCreate` (SettingsActivity.java:64), запрашивает строку через `Resources.getString`, ресурс не находится, приложение падает вместо подстановки значения по умолчанию.
  Связь ID `0x7f1200c4` с ключом `settings_notifications_title` в логах напрямую не показана, это вывод по порядку событий. Влияние нехватки памяти исключить нельзя (ram_total_mb=2048, heap_max_mb=192; признаков OOM в логах нет).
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
- **Expected result:** Требует уточнения. Из логов следует только, что приложение не должно аварийно завершаться при смене языка. Какой язык и текст показывать для строки без перевода в pl, в логах не указано.
- **Блокер для пользователя:** Не известно. Известно, что приложение аварийно завершается при смене языка на pl, поэтому применить этот язык через настройки в этом сценарии не удалось. В логах нет данных о том, работает ли приложение после перезапуска и сохраняется ли выбранный язык. Это основание для вывода.
- **Severity:** Critical. Crash приложения при штатном действии пользователя (смена языка в настройках) прерывает сессию, и функция смены языка на pl не выполняется. Не Blocker: в логах только один сценарий (en -> pl) на одном устройстве, остальной функционал не подтверждённо недоступен. Не Major: это полный crash, а не частичная неисправность.
- **Priority:** заполняет QA
- **Environment:** Android 11; com.example.mobileapp build 2.15.0; устройство Xiaomi Redmi 9A (ram_total_mb=2048, heap_max_mb=192); окружение (prod/stage) в логах не указано; источник логов — Confluence, страница id 5341186 «ADV-002 | Language Switch Crash Log»
- **Attachments:** заполняет QA
- **Assign:** QA team

## Комментарии в существующие задачи
Нет: задач с той же ошибкой в Jira не найдено.

## Спорные случаи (требуют решения человека)
Нет: похожие задачи не найдены, неоднозначных совпадений нет. Неустановленная причина ошибки спорным случаем не является.

## Результат публикации
Режим: публикация. Перед созданием выполнен повторный поиск дублей (`project = TMS AND text ~ "ERR-20261226-122028-01"`) — 0 задач, после создания подтверждено поиском в Jira.

### Созданные задачи
| ID ошибки | Номер | Ссылка | Название | Severity |
|---|---|---|---|---|
| ERR-20261226-122028-01 | TMS-41 | https://malkinaqai.atlassian.net/browse/TMS-41 | [ERR-20261226-122028-01] Crash приложения (Resources$NotFoundException) при смене языка en -> pl в настройках: SettingsActivity не пересоздаётся (Android 11, build 2.15.0) | Critical |

### Задачи с добавленным комментарием
Нет.

### Примечания
- Тип задачи: Баг; label: ERR-20261226-122028-01.
- Priority не задавался (заполняет QA); Jira выставила значение по умолчанию Medium.
- Assignee не задан (в задании указано «QA team», конкретный пользователь не определён); Attachments — заполняет QA.
- Спорные случаи не публиковались (их нет).
