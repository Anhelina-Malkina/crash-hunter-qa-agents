# Тестовая модель — run_id 20261226-175156

Режим: публикация выполнена (подготовка завершена ранее). Qase project code: CH.

## Созданные тестовые артефакты в Qase (публикация)
Перед созданием повторно проверено: сьюта по ERR-20261226-175156 в проекте CH нет (16 сьютов), поиск тест-кейсов по ID ошибки и `event_id` — 0 результатов. Создание подтверждено через qase_get.

| Артефакт | Qase ID | Ссылка | Название |
|---|---|---|---|
| Тест-сьют S1 | 65 | https://app.qase.io/project/CH?suite=65 | Crash при открытии deep link mobileapp://event/open без event_id из push-уведомления (ERR-20261226-175156-01) |
| Тест-кейс TC-1 | CH-270 | https://app.qase.io/case/CH-270 | Открытие push-уведомления weekend_event с deep link без event_id при холодном старте не приводит к crash (ERR-20261226-175156-01) |
| Тест-кейс TC-2 | CH-271 | https://app.qase.io/case/CH-271 | Открытие deep link mobileapp://event/open с корректным event_id открывает экран события (ERR-20261226-175156-01) |
| Чек-лист CL-1 | CH-272 | https://app.qase.io/case/CH-272 | [Чек-лист] Обработка deep link mobileapp://event/open без event_id вне сценария холодного старта из push (ERR-20261226-175156-01) |

Примечание: отдельной сущности «чек-лист» в инструментах Qase нет, CL-1 создан как тест-кейс с префиксом `[Чек-лист]`, проверки оформлены как шаги с ожидаемым результатом. Все три тест-кейса находятся в сьюте 65. Ссылки сформированы по шаблону Qase (app.qase.io), API ссылки не возвращал.

## Итог
- Тест-сьютов: 1
- Тест-кейсов: 2
- Чек-листов: 1
- Ошибок без спроектированных тестовых артефактов: нет

## Проверка существующих тестовых артефактов в Qase (только поиск)
- Проект Crash Hunter (CH) существует, 16 тест-сьютов
- Поиск тест-кейсов по `DeepLink`, `deep link`, `push`, `event_id` (title, description) и по ID ошибки `ERR-20261226-175156` дал 0 результатов
- Среди названий существующих тест-сьютов нет сьюта по deep link из push-уведомления
- Вывод: дублей нет, существующие артефакты использовать не нужно

## Тест-сьют

### S1. Crash при открытии deep link `mobileapp://event/open` без параметра `event_id` из push-уведомления (ERR-20261226-175156-01)
- ID ошибки: ERR-20261226-175156-01
- Описание: `IllegalArgumentException: Missing required parameter: event_id` в `DeepLinkRouter.requireParam` (DeepLinkRouter.java:112) → `DeepLinkRouter.route` (DeepLinkRouter.java:47) → `DeepLinkActivity.onCreate` (DeepLinkActivity.java:31), build 2.15.0, Android 11, Xiaomi Redmi 9A
- Входят: TC-1, TC-2, CL-1

## Тест-кейсы

### TC-1. Открытие push-уведомления weekend_event с deep link без event_id при холодном старте не приводит к crash
- Тип проверки: негативная
- ID ошибки: ERR-20261226-175156-01
- Сьют: S1
- Предусловия:
  - Установлен билд com.example.mobileapp 2.15.0, Android 11, устройство Xiaomi Redmi 9A (окружение из лога)
  - Приложение не запущено (процесс завершён), как в логе: `Start proc ... for activity ...DeepLinkActivity`
  - Есть возможность отправить на устройство push-уведомление кампании `weekend_event` с deep link `mobileapp://event/open` без параметра `event_id`. Способ отправки (сервис рассылки, тестовый push) требует уточнения: в логах не указан
  - Подключен logcat для просмотра логов приложения
- Тестовые данные:
  - Кампания push: `weekend_event`
  - Deep link: `mobileapp://event/open` (без параметров)
  - Тестовый пользователь: `<TEST_USER>` (не использовать реальные данные). Нужна ли авторизация, из логов не ясно, требует уточнения
- Шаги:
  1. Принудительно завершить приложение com.example.mobileapp и убедиться, что процесс не запущен
  2. Очистить logcat и начать его запись
  3. Отправить на устройство push-уведомление кампании `weekend_event` с deep link `mobileapp://event/open` без `event_id`
  4. Нажать на полученное push-уведомление
  5. Дождаться реакции приложения (не менее 10 секунд)
  6. Проверить logcat на записи `FATAL EXCEPTION`, `IllegalArgumentException: Missing required parameter: event_id` и `Sending signal. PID: ... SIG: 9`
- Ожидаемый результат:
  - До фикса (воспроизведение): приложение аварийно завершается на `DeepLinkActivity`, экран события не показан; в logcat есть `PushReceiver: App opened from push notification, campaign=weekend_event`, `DeepLinkRouter: Required parameter event_id is missing in deep link`, `FATAL EXCEPTION: main`, `java.lang.IllegalArgumentException: Missing required parameter: event_id` в `DeepLinkRouter.requireParam(DeepLinkRouter.java:112)`, процесс завершён `SIG: 9`
  - После фикса (ретест): приложение не аварийно завершается, процесс не убит; в logcat нет `FATAL EXCEPTION` и `IllegalArgumentException: Missing required parameter: event_id`. Что именно видит пользователь (fallback-экран, главный экран, сообщение об ошибке) требует уточнения у разработки

### TC-2. Открытие deep link `mobileapp://event/open` с корректным event_id открывает экран события
- Тип проверки: позитивная
- ID ошибки: ERR-20261226-175156-01
- Сьют: S1
- Предусловия:
  - Установлен билд com.example.mobileapp 2.15.0, Android 11, устройство Xiaomi Redmi 9A (окружение из лога)
  - Приложение не запущено (холодный старт)
  - Существует тестовое событие с известным идентификатором. Значение `event_id` и формат передачи параметра в ссылке (например, `?event_id=...`) в логах не указаны, требуют уточнения у разработки
  - Подключен logcat для просмотра логов приложения
- Тестовые данные:
  - Deep link: `mobileapp://event/open` с параметром `event_id=<TEST_EVENT_ID>` (значение и формат требуют уточнения)
  - Кампания push: `weekend_event`
  - Тестовый пользователь: `<TEST_USER>` (не использовать реальные данные)
- Шаги:
  1. Принудительно завершить приложение com.example.mobileapp
  2. Очистить logcat и начать его запись
  3. Отправить на устройство push-уведомление кампании `weekend_event` с deep link `mobileapp://event/open` и корректным `event_id=<TEST_EVENT_ID>`
  4. Нажать на полученное push-уведомление
  5. Дождаться открытия экрана
  6. Проверить logcat на записи `FATAL EXCEPTION` и `IllegalArgumentException`
- Ожидаемый результат:
  - Приложение открывается по deep link, процесс не завершён; открыт экран события с идентификатором `<TEST_EVENT_ID>` (содержимое экрана требует уточнения)
  - В logcat нет `Required parameter event_id is missing in deep link`, `FATAL EXCEPTION` и `IllegalArgumentException`
  - Одинаково до и после фикса: проверка подтверждает, что фикс не ломает штатный сценарий

## Чек-листы

### CL-1. Обработка deep link `mobileapp://event/open` без event_id вне сценария холодного старта из push
- Тип проверки: негативная
- ID ошибки: ERR-20261226-175156-01
- Сьют: S1
- Цель: уточнить условия возникновения ошибки (воспроизводимость в логах не установлена) и проверить ретест в смежных условиях
- Общие предусловия: билд com.example.mobileapp 2.15.0, Android 11, Xiaomi Redmi 9A; подключен logcat; deep link `mobileapp://event/open` без параметров
- Проверки:
  1. Открыть ссылку `mobileapp://event/open` без `event_id` напрямую на устройстве (не через push, например командой `adb shell am start -a android.intent.action.VIEW -d "mobileapp://event/open"`) при незапущенном приложении
     - Ожидаемый результат: до фикса — crash с `IllegalArgumentException: Missing required parameter: event_id`, что показывает, что причина в обработке ссылки клиентом, а не в содержимом push; после фикса — нет `FATAL EXCEPTION`, процесс не убит
  2. Открыть ссылку `mobileapp://event/open` без `event_id` при приложении, запущенном и находящемся в фоне (состояние «приложение в фоне» в логе не подтверждено, проверка уточняющая)
     - Ожидаемый результат: до фикса — фиксируется результат (crash или нет) для уточнения условий; после фикса — нет `FATAL EXCEPTION` и `IllegalArgumentException`, процесс не убит
  3. Нажать push-уведомление другой кампании (не `weekend_event`) с той же ссылкой `mobileapp://event/open` без `event_id` (кампания и способ отправки требуют уточнения)
     - Ожидаемый результат: до фикса — фиксируется результат для уточнения, ограничен ли crash кампанией `weekend_event`; после фикса — нет `FATAL EXCEPTION`, процесс не убит

## Ошибки, по которым тестовые артефакты не спроектированы
- Нет: по ERR-20261226-175156-01 тестовые артефакты спроектированы

## Неприменимые типы проверок

### ERR-20261226-175156-01
- Граничные: не применимы. Ошибка связана с отсутствием строкового параметра `event_id`, а не с числовым значением, лимитом или диапазоном; границ в логах нет
- Негативные и позитивные: применимы (TC-1, CL-1, TC-2)

## Открытые вопросы (требуют уточнения, в тестовых артефактах отмечены)
- Payload push-уведомления `weekend_event`: был ли `event_id` в исходной ссылке
- Формат и допустимые значения `event_id`
- Ожидаемое поведение приложения после фикса при отсутствии `event_id`
- Способ отправки тестового push на устройство
- Нужна ли авторизация пользователя для открытия deep link
