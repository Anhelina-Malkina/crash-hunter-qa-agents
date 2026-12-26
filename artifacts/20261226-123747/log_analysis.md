# Анализ логов

- run_id: 20261226-123747
- Источник: Confluence, pageId 4849689, страница «EVC-005 | Clean Session Log»
- Период: 12-20 11:20:05.007 – 11:23:02.331 (одна сессия)
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=14, device="Samsung Galaxy A54"
- Remote config version=57
- Чувствительные данные (имя, email, user_id) заменены метками `<USER_NAME>`, `<USER_EMAIL>`, `<USER_ID>` до анализа и в результат не включены.

## Результат

**Ошибок не найдено.**

В логах нет записей уровня crash, error, exception и warn. Все записи имеют уровень I (info) или D (debug).

## Список ошибок

Пусто. ID ошибок ERR-20261226-123747-<номер> не присваивались.

## Восстановленный ход сессии

Он не связан с ошибками и приведён только для справки.

1. Запуск приложения (`ActivityManager: Start proc 7402 ... MainActivity`).
2. Восстановление сессии пользователя (`AuthManager: User session restored, userId=<USER_ID>`).
3. Главное меню загрузилось за 1776 мс.
4. Загрузка и запуск уровня 3 (`Bundle level_03 loaded, size=18.4 MB`, `Level 3 started`).
5. Уровень 3 пройден (`score=8420, stars=3`). Прогресс сохранён (`Progress saved to save_slot_1.dat`).
6. Возврат в главное меню за 412 мс.
7. Приложение свёрнуто (`App moved to background`).

## Недостающие данные для точного вывода

Не требуются: ошибок нет.
