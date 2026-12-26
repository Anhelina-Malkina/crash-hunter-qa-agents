# Task design (run_id: 20261226-171926)

## Итог подготовки
- Новых баг-репортов: 1
- Комментариев в существующие задачи: 0
- Спорных случаев: 0
- Поиск в Jira (проект TMS, JQL по `OutOfMemoryError`, `PhotoAttachAdapter`, `WriteReview`, `OOM`, `crash`): похожих задач не найдено.
- В Jira ничего не создавалось (режим подготовки).

## Новые баг-репорты (сортировка по Severity)

### 1. Critical — ERR-20261226-171926-01

- **ID ошибки:** ERR-20261226-171926-01
- **Summary:** [ERR-20261226-171926-01] Android: crash (OutOfMemoryError) в PhotoAttachAdapter.loadPreview при выборе 4 фото из галереи на экране WriteReview (декодирование 4000x3000 ARGB_8888 без уменьшения, scale=1)
- **Issue type:** Bug
- **Precondition:** Пользователь авторизован (`POST /api/v3/auth/login status=200`). Открыты экраны Product (sku=SKU-30561) и WriteReview (sku=SKU-30561). Устройство с ограниченной памятью: ram_total_mb=2048, heap_max_mb=192. Размер и формат исходных фото на диске неизвестны.
- **Steps:** Неизвестны. Из логов восстановлена только последовательность пользователя:
  1. Войти в приложение.
  2. Открыть экран Product, sku=SKU-30561.
  3. Открыть экран WriteReview, sku=SKU-30561.
  4. Нажать AttachPhotos, source=device_gallery, выбрать 4 фото.

  Воспроизводимость, зависимость от количества и размера фото не установлены.
- **Actual result:** После выбора 4 фото приложение декодирует изображения 4000x3000 ARGB_8888 (по 48000000 байт, scale=1). После трёх декодирований `heap_used_mb=176` при `heap_max_mb=192` (WARN), затем `java.lang.OutOfMemoryError` в `BitmapFactory.decodeFile` из `PhotoAttachAdapter.loadPreview` (PhotoAttachAdapter.kt:57), вызванного из `onBindViewHolder` (PhotoAttachAdapter.kt:41), и процесс завершается (CRASH, uptime_s=36). Причина не установлена. Вариант из log_analysis.md (предположение): превышение heap при декодировании полноразмерных изображений для превью без уменьшения. Не ясно, декодировалось ли 4-е изображение или повторно одно из первых (залогировано 3 декодирования при selected=4), нет данных об освобождении/переиспользовании bitmap, нет полного stack trace.
- **Фрагмент лога:**
  ```
  2026-12-14T21:03:20.015Z DEBUG [client] session_id=<SESSION_ID> Decoding image: size=4000x3000 config=ARGB_8888 bytes=48000000 scale=1
  2026-12-14T21:03:20.640Z DEBUG [client] ... Decoding image: size=4000x3000 config=ARGB_8888 bytes=48000000 scale=1
  2026-12-14T21:03:21.288Z DEBUG [client] ... Decoding image: size=4000x3000 config=ARGB_8888 bytes=48000000 scale=1
  2026-12-14T21:03:21.301Z WARN  [client] session_id=<SESSION_ID> Memory: heap_used_mb=176 heap_max_mb=192
  2026-12-14T21:03:21.940Z ERROR [client] session_id=<SESSION_ID> java.lang.OutOfMemoryError: Failed to allocate a 48000012 byte allocation with 12582912 free bytes and 12MB until OOM
  at android.graphics.BitmapFactory.decodeFile(BitmapFactory.java:512)
  at com.example.mobileapp.review.PhotoAttachAdapter.loadPreview(PhotoAttachAdapter.kt:57)
  at com.example.mobileapp.review.PhotoAttachAdapter.onBindViewHolder(PhotoAttachAdapter.kt:41)
  2026-12-14T21:03:22.105Z CRASH [client] session_id=<SESSION_ID> Application terminated unexpectedly: FATAL EXCEPTION main OutOfMemoryError uptime_s=36
  ```
  Строки приведены только из log_analysis.md, других строк до и после в нём нет.
- **Expected result:** Требует уточнения. Из логов следует только, что приложение не должно аварийно завершаться при прикреплении фото к отзыву. Ожидаемое поведение (уменьшение изображений для превью, лимит количества фото и т.п.) в логах не определено.
- **Блокер для пользователя:** Да, для зафиксированного сценария. При прикреплении 4 фото на экране WriteReview приложение аварийно завершилось, и пользователь не смог отправить отзыв с фото. Охват (другие устройства, ОС, количество фото) из логов не определён.
- **Severity:** Critical. Crash приложения при прикреплении фото к отзыву: пользователь теряет экран и введённые данные, прикрепить фото в зафиксированном сценарии не может. Охват не подтверждён: в логах один билд, одно устройство (Xiaomi Redmi 9A) и один запуск, поэтому Blocker не выставлен.
- **Priority:** заполняет QA
- **Environment:** Платформа Android 11, устройство Xiaomi Redmi 9A (ram_total_mb=2048, heap_max_mb=192), приложение com.example.mobileapp, build 2.15.0. Окружение (prod/stage) в логах не указано.
- **Attachments:** заполняет QA
- **Assign:** QA team

## Комментарии в существующие задачи
Нет.

## Результат публикации
Проверка дублей перед созданием (JQL по ERR-20261226-171926-01, PhotoAttachAdapter, OutOfMemoryError): совпадений нет.

Созданные задачи:
- TMS-66 — https://malkinaqai.atlassian.net/browse/TMS-66 — [ERR-20261226-171926-01] Android: crash (OutOfMemoryError) в PhotoAttachAdapter.loadPreview при выборе 4 фото из галереи на экране WriteReview (Critical)
  - Примечание: Assignee «QA team» не назначен (в Jira нет однозначного пользователя), Priority и Attachments заполняет QA.

Задачи с добавленным комментарием: нет.

## Спорные случаи (требуют решения человека)
Нет.
