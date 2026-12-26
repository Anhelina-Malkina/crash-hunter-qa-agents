# Анализ логов

## Краткое описание логов
- Источник: Confluence, страница «EVC-001 | Shop Crash Log» (pageId=4784130)
- Период: 12-20 18:32:01.102 – 18:32:10.261 (год в логах не указан)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=14, device="Samsung Galaxy A54"
- Чувствительные данные (имя, email, user_id) заменены метками `<USER_NAME>`, `<USER_EMAIL>`, `<USER_ID>` до анализа
- Найдено записей уровня crash/error/exception/warn: 10 (1 × W, 9 × E из одного стектрейса). Они объединены в 1 ошибку.
- Всего ошибок: 1

## Список ошибок

### ERR-20261226-173445-01

- **Тип:** crash (FATAL EXCEPTION, `java.lang.NullPointerException`). Предшествующее предупреждение (warn) входит в ту же цепочку.
- **Шаги пользователя перед ошибкой:**
  1. Запуск приложения (`Start proc 8841 ... MainActivity`)
  2. Восстановление сессии пользователя (`User session restored, userId=<USER_ID>`)
  3. Загрузка главного меню (`Main menu loaded in 1784 ms`)
  4. Открытие магазина в категории `gems` (`Opening shop, category=gems`)
  5. Магазин пытается загрузить предложения из кэша, кэш пуст, происходит крэш
- **Место сбоя:** клиент (Android-приложение, `ShopActivity.renderFeaturedOffer`, `ShopActivity.java:142`, вызывается из `onCreate`, `ShopActivity.java:67`)
- **Цепочка событий (в порядке времени):**
  1. Первопричина (по логам): кэш предложений пуст, `featuredOffer=null`
  2. Следствие: код вызывает `Offer.getTitle()` у null-объекта, возникает NPE
  3. Последствие: приложение завершается (SIG 9, PID 8841)
- **Предполагаемая причина (предположение, не подтверждённый факт):** `ShopActivity.renderFeaturedOffer` не проверяет `featuredOffer` на null. Когда кэш предложений пуст, он обращается к `Offer.getTitle()` у null-объекта. Приложение при этом не показывает пустое состояние и не запрашивает предложения из другого источника.
- **Строки логов, подтверждающие вывод:**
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
  Остальные строки стектрейса (`android.app.Activity.performCreate`, `ActivityThread.performLaunchActivity`, `ActivityThread.handleLaunchActivity`, `Handler.dispatchMessage`, `Looper.loop`, `ActivityThread.main`) относятся к системным вызовам и не меняют вывод.
- **Недостающие данные для точного вывода:**
  - Неизвестно, почему кэш предложений пуст: первый запуск, очистка кэша, ошибка предыдущей загрузки с сервера или истёкший срок кэша. В логах нет записей о заполнении кэша или запросах к серверу.
  - Нет кода `ShopActivity.java:142` и `ShopActivity.java:67`, поэтому нельзя подтвердить, что проверки на null нет.
  - Неизвестно, воспроизводится ли крэш для других категорий магазина, кроме `gems`.
  - Неизвестно, воспроизводится ли крэш на других версиях билда, версиях ОС и устройствах. В логах есть только build 2.15.0, Android 14, Samsung Galaxy A54.
  - Неизвестно, как часто это происходит и было ли у пользователя подключение к сети.

## Проверка по Completion Criteria
- Все записи warn/error/crash найдены и объединены в одну ошибку: да
- У ошибки есть уникальный ID: да
- Все поля Output заполнены: да
- Причина подтверждена строками логов: да
- Недостающие данные указаны: да
- Чувствительных данных пользователя в результате нет: да
