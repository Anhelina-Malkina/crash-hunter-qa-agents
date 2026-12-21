# Анализ логов — run_id 20261221-214819

## Краткое описание логов
- Источник: Confluence, страница pageId=4784130, "EVC-001 | Shop Crash Log" (версия 4)
- Период: 12-20 18:32:01.102 – 18:32:10.261
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android 14, device="Samsung Galaxy A54"
- Чувствительные данные (имя, email, user_id) заменены метками до анализа: `<USER_NAME>`, `<EMAIL>`, `<USER_ID>`
- Найдено записей уровня crash/error/exception/warn: 10 строк (1 W + 9 E, включая stack trace). Объединены в 1 ошибку (цепочка: warn → fatal exception).
- Итого ошибок: 1

## Список ошибок

### ERR-20261221-214819-01

**Тип:** crash (FATAL EXCEPTION, `java.lang.NullPointerException`); предшествующее предупреждение — warn

**Шаги пользователя перед ошибкой (восстановлены по логам):**
1. Запуск приложения (`Start proc 8841 ... MainActivity`)
2. Восстановление сессии пользователя (`User session restored, userId=<USER_ID>`)
3. Загрузка главного меню (`Main menu loaded in 1784 ms`)
4. Открытие магазина, категория `gems` (`Opening shop, category=gems`)
5. Приложение загружает офферы из кэша; кэш пуст (`Offers cache is empty, featuredOffer=null`)
6. Приложение аварийно завершается при открытии экрана магазина

**Место сбоя:** клиент (`ShopActivity.renderFeaturedOffer`, вызывается из `ShopActivity.onCreate`). Возможный вклад контента/сервера (отсутствие данных офферов) — см. ниже.

**Цепочка (в порядке времени):**
1. Первопричина/предпосылка: кэш офферов пуст, `featuredOffer=null` (warn)
2. Следствие: `renderFeaturedOffer` вызывает `Offer.getTitle()` на null — NullPointerException в `onCreate` (crash)
3. Итог: процесс завершён сигналом SIG 9

**Предполагаемая причина (предположение, не подтверждённый факт):**
Код `ShopActivity.renderFeaturedOffer` не проверяет `featuredOffer` на null. При пустом кэше офферов (`featuredOffer=null`) вызов `getTitle()` приводит к NPE при создании экрана. Почему кэш пуст (первый запуск, очистка кэша, ошибка загрузки, отсутствие featured-оффера в контенте) — по логам не определить.

**Строки логов, подтверждающие вывод:**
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
(остальные строки stack trace — `android.app.Activity.performCreate`, `ActivityThread.performLaunchActivity`, `handleLaunchActivity`, `Handler.dispatchMessage`, `Looper.loop`, `ActivityThread.main` — системные фреймы запуска Activity)

**Недостающие данные для точного вывода:**
- Причина пустого кэша офферов (первый запуск, очистка кэша, неудачная загрузка с сервера) — в логах нет записей о сетевом запросе офферов или предыдущем наполнении кэша
- Ответ сервера по офферам и наличие featured-оффера в контенте
- Воспроизводимость (только при пустом кэше или также при непустом)
- Состояние сети на устройстве
- Является ли категория `gems` единственной затронутой (другие категории не проверялись)
- Исходный код `ShopActivity.java` (строки 67 и 142)

## Проверка по Completion Criteria
- Все записи crash/error/exception/warn учтены: да
- Повторы объединены: да (warn и stack trace — одна ошибка)
- Уникальный ID присвоен: да
- Все поля Output заполнены: да
- Причина подтверждена строками логов: да
- Недостающие данные указаны: да
- Чувствительные данные отсутствуют: да
