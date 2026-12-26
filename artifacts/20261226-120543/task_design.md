# Task design — run_id 20261226-120543

Режим: подготовка (в Jira ничего не создавалось).
Источник: artifacts/20261226-120543/log_analysis.md
Jira project key: TMS

## Итог
- Ошибок в log_analysis.md: 1
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Результат поиска дублей в Jira (только поиск)
Запросы по проекту TMS: `NullPointerException`, `renderFeaturedOffer`, `ShopActivity`, `ShopRepository`, `featuredOffer`, `Offer`, `gems`, `shop`/`магазин`, `краш`, `NPE`, ID ошибки `ERR-20261226-120543-01`.
- Точных совпадений нет.
- Найдены только нерелевантные задачи (другие ошибки, другая функциональность):
  - TMS-15: OutOfMemoryError в PhotoAttachAdapter.loadPreview (WriteReview)
  - TMS-6: NullReferenceException в BonusPopup.ShowCoupon (ежедневный бонус, купон)
  - TMS-7: «Unknown coupon skipped» в Wallet
- Вывод: дубля нет, нужен новый баг-репорт.

## Сводка (отсортировано по Severity)
| Severity | ID ошибки | Действие | Summary |
|---|---|---|---|
| Critical | ERR-20261226-120543-01 | Новая задача | см. ниже |

## Новые баг-репорты

### Баг-репорт 1 (Critical)

- **ID ошибки:** ERR-20261226-120543-01
- **Summary:** [Android 2.15.0] Краш приложения (NullPointerException в ShopActivity.renderFeaturedOffer) при открытии магазина в категории gems, если кэш предложений пуст (featuredOffer=null) [ERR-20261226-120543-01]
- **Precondition:**
  - Android 14, Samsung Galaxy A54, приложение com.example.mobileapp build 2.15.0
  - Пользователь авторизован (сессия восстановлена автоматически)
  - Кэш предложений магазина пуст (`Offers cache is empty, featuredOffer=null`); причина пустого кэша неизвестна
- **Steps:** неизвестны. По логам действия пользователя перед сбоем: запуск приложения → автоматическое восстановление сессии → загрузка главного меню (1784 мс) → открытие магазина в категории `gems`. Воспроизведение этих шагов не проверялось; как получить пустой кэш, неизвестно.
- **Actual result:** При открытии магазина (`Opening shop, category=gems`) `ShopRepository` не находит предложения в кэше и логирует `featuredOffer=null`. `ShopActivity.renderFeaturedOffer` вызывает `Offer.getTitle()` на null, возникает NullPointerException в главном потоке, процесс приложения завершается (FATAL EXCEPTION, SIG 9). Причина не установлена; по логам вероятно: в `renderFeaturedOffer` нет проверки на null (предположение). Варианты из log_analysis.md: причина пустого кэша (первый запуск, очистка кэша, сбой записи, истёк срок хранения); не выполняется запрос предложений с сервера или fallback при пустом кэше (в логах нет сетевых запросов магазина).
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
- **Expected result:** требует уточнения. По логам видно только, что приложение не должно завершаться аварийно при пустом кэше предложений; ожидаемое поведение магазина в этом случае (fallback, запрос с сервера, пустое состояние) не следует из логов.
- **Блокер для пользователя:** да, для открытия магазина в описанном состоянии: приложение аварийно завершается при открытии магазина, и пользователь не может им воспользоваться. Повторяемость и наличие обходного пути неизвестны: в логах один случай, нет данных о других категориях и предыдущих открытиях магазина.
- **Severity:** Critical. Краш приложения при открытии магазина: пользователь теряет текущую сессию и доступ к магазину (покупка предложений в категории gems). Не Blocker: условие сбоя (пустой кэш) и повторяемость не подтверждены, влияние на все функции приложения не показано.
- **Priority:** заполняет QA
- **Environment:** Android 14, Samsung Galaxy A54, com.example.mobileapp build 2.15.0; окружение (prod/stage) в логах не указано; источник: Confluence "EVC-001 | Shop Crash Log" (pageId 4784130)
- **Attachments:** заполняет QA
- **Assign:** QA team

## Комментарии в существующие задачи
Нет.

## Спорные случаи (требуют решения человека)
Нет.

## Проверка по Completion Criteria
- По каждой ошибке (1 из 1) подготовлен баг-репорт: да
- Все поля шаблона заполнены, кроме полей QA: да
- Severity обоснован: да
- Есть фрагмент лога: да
- Дублей нет: да
- Чувствительных данных нет (user_id, имя, email в отчёт не включены): да

## Публикация в Jira
Выполнена (режим публикации). Перед созданием проверен дубль в Jira (JQL по ID ошибки и `renderFeaturedOffer`) — совпадений нет.

### Созданные задачи
| Номер | Ссылка | Название | ID ошибки | Severity |
|---|---|---|---|---|
| TMS-36 | https://malkinaqai.atlassian.net/browse/TMS-36 | [Android 2.15.0] Краш приложения (NullPointerException в ShopActivity.renderFeaturedOffer) при открытии магазина в категории gems, если кэш предложений пуст (featuredOffer=null) [ERR-20261226-120543-01] | ERR-20261226-120543-01 | Critical |

Тип задачи: Баг. Priority и Attachments оставлены для QA. Поле Assignee («QA team») не установлено: в Jira не указан конкретный accountId, указано в описании.

### Комментарии в существующие задачи
Нет.
