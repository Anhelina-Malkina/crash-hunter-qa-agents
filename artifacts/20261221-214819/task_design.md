# Task Design — run_id 20261221-214819

Статус: подготовка (в Jira ничего не создавалось)
Jira project: TMS
Источник: artifacts/20261221-214819/log_analysis.md

## Итог подготовки
- Ошибок в log_analysis.md: 1
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев: 0

## Поиск дублей в Jira (только чтение)
JQL-запросы по проекту TMS:
1. `text ~ "NullPointerException" OR text ~ "renderFeaturedOffer" OR text ~ "featuredOffer" OR text ~ "ERR-20261221-214819-01" OR summary ~ "ShopActivity"` → 0 задач
2. `text ~ "shop" OR text ~ "магазин" OR text ~ "offers" OR text ~ "crash" OR text ~ "EVC-001"` → 3 задачи, не связанные с этой ошибкой:
   - TMS-15 — OutOfMemoryError в PhotoAttachAdapter.loadPreview (экран WriteReview) — другая ошибка
   - TMS-7 — купон coupon_winter_2026 пропускается в Wallet — другая ошибка
   - TMS-6 — NullReferenceException в BonusPopup.ShowCoupon — другой компонент и другая причина

Вывод: задач с той же ошибкой нет, нужен новый баг-репорт.

---

## Баг-репорты (отсортированы по Severity: Blocker → Critical → Major → Minor)

### 1. [Critical] ERR-20261221-214819-01

- **Тип задачи в Jira:** Баг
- **ID ошибки:** ERR-20261221-214819-01
- **Summary:** [Android 2.15.0] Краш приложения (NullPointerException в ShopActivity.renderFeaturedOffer) при открытии магазина (категория gems), если кэш офферов пуст и featuredOffer=null [ERR-20261221-214819-01]
- **Precondition:** Кэш офферов пуст (`Offers cache is empty, featuredOffer=null`). Причина пустого кэша не установлена (первый запуск, очистка кэша, ошибка загрузки или отсутствие featured-оффера в контенте). Пользователь авторизован, сессия восстановлена.
- **Steps:**
  Точные шаги воспроизведения неизвестны. По логам действия пользователя были такими:
  1. Запустить приложение (MainActivity).
  2. Дождаться восстановления сессии и загрузки главного меню.
  3. Открыть магазин, категория `gems`.
  4. Приложение загружает офферы из кэша, кэш пуст.
  Нужно уточнить, как привести кэш офферов в пустое состояние.
- **Actual result:** При открытии экрана магазина приложение аварийно завершается: `ShopActivity.renderFeaturedOffer` (ShopActivity.java:142, вызов из `onCreate`, ShopActivity.java:67) вызывает `Offer.getTitle()` на null, возникает `java.lang.NullPointerException`, процесс завершается сигналом SIG 9. Причина не установлена. Вероятно, код не проверяет `featuredOffer` на null (предположение, не подтверждено). Варианты причины пустого кэша из log_analysis.md: первый запуск, очистка кэша, неудачная загрузка с сервера, отсутствие featured-оффера в контенте. В логах нет записей о сетевом запросе офферов.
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
  (остальные фреймы stack trace — системные: Activity.performCreate, ActivityThread.performLaunchActivity, handleLaunchActivity, Handler.dispatchMessage, Looper.loop, ActivityThread.main)
- **Expected result:** Требует уточнения. Из логов следует только, что приложение не должно аварийно завершаться при отсутствии featured-оффера. Какое поведение нужно (экран магазина без featured-оффера, заглушка, повторная загрузка офферов), логи не показывают.
- **Блокер для пользователя:** Да, в зафиксированном сценарии. Приложение аварийно завершается при открытии магазина, поэтому пользователь не может открыть экран магазина (категория `gems`). Воспроизводимость при повторном запуске, при непустом кэше и в других категориях не известна, в логах этих данных нет.
- **Severity:** Critical. Это краш приложения при открытии магазина: пользователь теряет сессию и доступ к экрану магазина, а значит и к покупкам. Это не Blocker, потому что остальные функции приложения не заблокированы: главное меню загрузилось (`Main menu loaded in 1784 ms`). Условия воспроизведения не подтверждены: возможно, краш происходит только при пустом кэше.
- **Priority:** заполняет QA
- **Environment:** Android 14, устройство Samsung Galaxy A54, приложение com.example.mobileapp, build 2.15.0, окружение не указано в логах (источник: Confluence, страница "EVC-001 | Shop Crash Log", версия 4)
- **Attachments:** заполняет QA
- **Assign:** QA team

**Что нужно уточнить (для разработки и QA):**
- причина пустого кэша офферов: первый запуск, очистка кэша, ошибка загрузки или отсутствие featured-оффера в контенте
- ответ сервера по офферам и наличие featured-оффера в контенте
- воспроизводится ли краш только при пустом кэше
- состояние сети на устройстве
- затронуты ли другие категории магазина, кроме `gems`
- код `ShopActivity.java` (строки 67 и 142)

---

## Комментарии в существующие задачи
Нет.

## Спорные случаи (требуют решения человека)
Нет. Все ошибки однозначно определены как новые: похожих задач в Jira не найдено. Неустановленная причина ошибки не является спорным случаем.

---

## Результаты публикации
Статус публикации: SUCCESS (2026-12-21). Перед созданием дубль перепроверен JQL (`project = TMS AND (text ~ "ERR-20261221-214819-01" OR text ~ "renderFeaturedOffer" OR summary ~ "ShopActivity")` → 0 задач). Ошибок и Timeout не было, повторных попыток не было.

### Созданные задачи
| Номер | Ссылка | Название | ID ошибки | Severity |
|---|---|---|---|---|
| TMS-29 | https://malkinaqai.atlassian.net/browse/TMS-29 | [Android 2.15.0] Краш приложения (NullPointerException в ShopActivity.renderFeaturedOffer) при открытии магазина (категория gems), если кэш офферов пуст и featuredOffer=null [ERR-20261221-214819-01] | ERR-20261221-214819-01 | Critical |

Тип задачи: Баг. Статус в Jira: «К выполнению». Подтверждено чтением задачи после создания.

Примечания:
- Priority не заполнялся (по шаблону заполняет QA); Jira поставила значение по умолчанию Medium. Severity Critical указана в описании.
- Assignee не назначен: «QA team» не является пользователем Jira, исполнителя в Jira не удалось определить однозначно. Указано в описании.
- Attachments не добавлялись (заполняет QA).

### Добавленные комментарии
Нет (в подготовке комментариев не было).

### Не опубликовано
Спорных случаев нет.
