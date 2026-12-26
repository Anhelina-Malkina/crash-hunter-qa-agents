Эталонный пример оформления баг-репорта для Jira. Это образец оформления: содержание каждый раз берётся из log_analysis.md.

- **ID ошибки:** ERR-20261226-152355-01
- **Summary:** [ERR-20261226-152355-01] Android: crash (NullPointerException) в ShopActivity.renderFeaturedOffer при открытии магазина (category=gems), если кэш предложений пуст (featuredOffer=null)
- **Issue type:** Bug
- **Precondition:** Пользователь авторизован (сессия восстановлена при запуске). Кэш предложений магазина пуст. Причина пустого кэша неизвестна: в логах нет записей о заполнении кэша и запросах к серверу.
- **Steps:** Неизвестны. Из логов восстановлена только последовательность пользователя:
  1. Запустить приложение (`MainActivity`).
  2. Сессия пользователя восстанавливается автоматически.
  3. Главное меню загружается (1784 мс).
  4. Открыть магазин в категории `gems`.

  Условие пустого кэша и стабильность воспроизведения не установлены.
- **Actual result:** При открытии магазина (`Opening shop, category=gems`) приложение загружает предложения из кэша. `ShopRepository` сообщает `Offers cache is empty, featuredOffer=null`. `ShopActivity.renderFeaturedOffer` (ShopActivity.java:142) вызывает `Offer.getTitle()` на null. Это приводит к `java.lang.NullPointerException`, необработанному исключению в `ShopActivity.onCreate` (ShopActivity.java:67) и завершению процесса (SIG: 9). Причина не установлена. Возможные варианты из log_analysis.md: в `renderFeaturedOffer` нет проверки на null, при пустом кэше нет fallback (загрузка с сервера или скрытие блока), причина пустого кэша неизвестна (первый запуск, очистка кэша, истечение срока или ошибка предыдущей загрузки).
- **Фрагмент лога:**
  ```
  12-20 18:32:10.221  8841  8841 I ShopActivity: Opening shop, category=gems
  12-20 18:32:10.236  8841  8841 D ShopRepository: Loading offers from cache
  12-20 18:32:10.240  8841  8841 W ShopRepository: Offers cache is empty, featuredOffer=null
  12-20 18:32:10.247  8841  8841 E AndroidRuntime: FATAL EXCEPTION: main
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