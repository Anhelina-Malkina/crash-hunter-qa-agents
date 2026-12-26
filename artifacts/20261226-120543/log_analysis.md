# Анализ логов — run_id 20261226-120543

## Краткое описание логов
- Источник: страница Confluence "EVC-001 | Shop Crash Log" (pageId 4784130)
- Период: 12-20 18:32:01.102 – 18:32:10.261 (год в логах не указан)
- Приложение: com.example.mobileapp, build 2.15.0, платформа Android 14, устройство Samsung Galaxy A54
- Чувствительные данные (имя, email, user_id) заменены метками `<USER_NAME>`, `<USER_EMAIL>`, `<USER_ID>` до анализа
- Найдено записей уровня crash/error/exception/warn: 1 warn + 1 crash (FATAL EXCEPTION, NullPointerException), объединены в одну ошибку
- Всего уникальных ошибок: 1

## Список ошибок

### ERR-20261226-120543-01

- **Тип:** crash (FATAL EXCEPTION, `java.lang.NullPointerException`); предшествующее предупреждение warn
- **Шаги пользователя перед ошибкой** (восстановлены по логам):
  1. Запуск приложения com.example.mobileapp (`Start proc ... for activity .../.MainActivity`)
  2. Сессия пользователя восстановлена автоматически (`User session restored, userId=<USER_ID>`), повторная авторизация не требовалась
  3. Главное меню загружено за 1784 мс
  4. Пользователь открыл магазин в категории `gems` (`Opening shop, category=gems`)
  5. Магазин попытался загрузить предложения из кэша; кэш пуст, `featuredOffer=null`
  6. При отрисовке главного предложения в `ShopActivity.onCreate` приложение аварийно завершилось (SIGKILL процессом приложения)
- **Место сбоя:** клиент (Android-приложение, `ShopActivity.renderFeaturedOffer`)
- **Цепочка событий (по времени):**
  1. Первопричина: кэш предложений пуст, `featuredOffer=null` (warn)
  2. `renderFeaturedOffer` вызывает `Offer.getTitle()` на null без проверки (NullPointerException)
  3. Необработанное исключение в главном потоке приводит к завершению процесса (FATAL EXCEPTION, signal 9)
- **Предполагаемая причина (предположение, не подтверждённый факт):** в `ShopActivity.renderFeaturedOffer` нет проверки на null для `featuredOffer`. Когда кэш предложений пуст, `featuredOffer` равен null, и вызов `getTitle()` приводит к NPE при открытии магазина. Также возможно, что при пустом кэше не выполняется запрос предложений с сервера или fallback, но по логам это подтвердить нельзя.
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
- **Недостающие данные для точного вывода:**
  - Почему кэш предложений пуст (первый запуск, очистка кэша, сбой записи кэша, истёк срок хранения)
  - Была ли попытка получить предложения с сервера после пустого кэша; в логах нет сетевых запросов магазина
  - Состояние сети на устройстве
  - Воспроизводимость: только в категории `gems` или во всех категориях магазина
  - Исходный код `ShopActivity.java` (строки 67 и 142) и `ShopRepository` для подтверждения отсутствия проверки на null
  - Были ли у пользователя предыдущие успешные открытия магазина на этом билде

## Проверка по Completion Criteria
- Все записи warn/error/crash учтены и объединены в одну ошибку: да
- У ошибки уникальный ID: да
- Все поля раздела Output заполнены: да
- Причина подтверждена строками логов: да
- Недостающие данные указаны: да
- Чувствительные данные в результате отсутствуют: да (имя, email и user_id заменены метками)
