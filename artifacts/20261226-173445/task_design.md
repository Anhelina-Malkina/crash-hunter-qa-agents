# Task Design

- run_id: 20261226-173445
- Режим: подготовка выполнена, публикация выполнена (TMS-68)
- Jira project key: TMS
- Источник: artifacts/20261226-173445/log_analysis.md

## Итог подготовки
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Проверка дублей в Jira (только поиск)
Поиск в проекте TMS:
1. `text ~ "ERR-20261226-173445-01"`: задач не найдено
2. `text ~ "NullPointerException" OR "ShopActivity" OR "renderFeaturedOffer" OR "featuredOffer"`: задач не найдено
3. `summary ~ "shop" OR "магазин" OR "crash"`: найдена 1 задача, TMS-66

Найденная задача не совпадает с ошибкой, поэтому комментарий в неё не нужен и спорным случаем она не является:
- TMS-66 `[ERR-20261226-171926-01] Android: crash (OutOfMemoryError) в PhotoAttachAdapter.loadPreview ...`. Это другая ошибка: OutOfMemoryError, экран WriteReview, другое устройство и другая ОС. Общее только приложение и build 2.15.0.

Вывод: ERR-20261226-173445-01 не имеет дубля в Jira, нужен новый баг-репорт.

## Баг-репорты (сортировка по Severity: Blocker → Critical → Major → Minor)

### 1. Severity: Critical — ERR-20261226-173445-01

- **ID ошибки:** ERR-20261226-173445-01
- **Summary:** [ERR-20261226-173445-01] Android: crash (NullPointerException) в ShopActivity.renderFeaturedOffer при открытии магазина (category=gems), если кэш предложений пуст (featuredOffer=null)
- **Issue type:** Bug (в проекте TMS тип называется «Баг»)
- **Precondition:** Пользователь авторизован (сессия восстановлена при запуске). Кэш предложений магазина пуст. Причина пустого кэша неизвестна: в логах нет записей о заполнении кэша и запросах к серверу.
- **Steps:** Неизвестны. Из логов восстановлена только последовательность пользователя:
  1. Запустить приложение (`MainActivity`).
  2. Сессия пользователя восстанавливается автоматически.
  3. Главное меню загружается (1784 мс).
  4. Открыть магазин в категории `gems`.

  Условие пустого кэша и стабильность воспроизведения не установлены.
- **Actual result:** При открытии магазина (`Opening shop, category=gems`) приложение загружает предложения из кэша. `ShopRepository` сообщает `Offers cache is empty, featuredOffer=null`. `ShopActivity.renderFeaturedOffer` (ShopActivity.java:142) вызывает `Offer.getTitle()` на null. Это приводит к `java.lang.NullPointerException`, необработанному исключению в `ShopActivity.onCreate` (ShopActivity.java:67) и завершению процесса (SIG: 9). Причина не установлена. Возможные варианты из log_analysis.md: в `renderFeaturedOffer` нет проверки на null, при пустом кэше нет fallback (загрузка с сервера или показ пустого состояния), причина пустого кэша неизвестна (первый запуск, очистка кэша, истечение срока или ошибка предыдущей загрузки).
- **Фрагмент лога:**
  ```
  12-20 18:32:10.221  8841  8841 I ShopActivity: Opening shop, category=gems
  12-20 18:32:10.236  8841  8841 D ShopRepository: Loading offers from cache
  12-20 18:32:10.240  8841  8841 W ShopRepository: Offers cache is empty, featuredOffer=null
  12-20 18:32:10.247  8841  8841 E AndroidRuntime: FATAL EXCEPTION: main
  12-20 18:32:10.247  8841  8841 E AndroidRuntime: Process: com.example.mobileapp, PID: 8841
  12-20 18:32:10.247  8841  8841 E AndroidRuntime: java.lang.NullPointerException: Attempt to invoke virtual method 'java.lang.String com.example.mobileapp.shop.Offer.getTitle()' on a null object reference
  12-20 18:32:10.247  8841  8841 E AndroidRuntime: 	at com.example.mobileapp.shop.ShopActivity.renderFeaturedOffer(ShopActivity.java:142)
  12-20 18:32:10.247  8841  8841 E AndroidRuntime: 	at com.example.mobileapp.shop.ShopActivity.onCreate(ShopActivity.java:67)
  12-20 18:32:10.261  8841  8841 I Process : Sending signal. PID: 8841 SIG: 9
  ```
  Других строк до и после в log_analysis.md нет. Строки приведены только из него.
- **Expected result:** Требует уточнения. Из логов следует только, что приложение не должно аварийно завершаться при пустом кэше предложений. Ожидаемое поведение (fallback, загрузка с сервера, скрытие блока) в логах не определено.
- **Блокер для пользователя:** Да, для зафиксированного сценария. После открытия магазина (`category=gems`) приложение аварийно завершилось (SIG: 9), и пользователь не получил доступ к магазину. Охват (другие категории, билды, устройства) из логов не определён.
- **Severity:** Critical. Crash приложения при открытии магазина (`category=gems`) приводит к аварийному завершению процесса (SIG: 9) и недоступности магазина для пользователя в зафиксированном сценарии. Охват не подтверждён: в логах один билд, одно устройство и одна категория. Поэтому Blocker не выставлен.
- **Priority:** заполняет QA
- **Environment:** Платформа Android 14, устройство Samsung Galaxy A54, приложение com.example.mobileapp, build 2.15.0. Окружение (prod/stage) в логах не указано.
- **Attachments:** заполняет QA
- **Assign:** QA team

## Комментарии в существующие задачи
Нет.

## Спорные случаи (требуют решения человека)
Нет.

## Результат публикации
Публикация выполнена. Перед созданием повторно проверен дубль в Jira (`project = TMS AND text ~ "ERR-20261226-173445-01"`): задач не найдено.

### Созданные задачи
| Номер | Ссылка | Название | Severity |
|---|---|---|---|
| TMS-68 | https://malkinaqai.atlassian.net/browse/TMS-68 | [ERR-20261226-173445-01] Android: crash (NullPointerException) в ShopActivity.renderFeaturedOffer при открытии магазина (category=gems), если кэш предложений пуст (featuredOffer=null) | Critical |

Тип задачи в Jira: «Баг». Поля Priority и Attachments не заполнены (заполняет QA). Значение «Assign: QA team» указано в описании задачи, поле Assignee не заполнялось.

### Задачи с добавленным комментарием
Нет.
