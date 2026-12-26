# Анализ логов (run_id: 20261226-171926)

## Краткое описание логов
- Источник: Confluence, страница "Logs export #6" (id 3506186)
- Период: 2026-12-14T21:02:45.330Z – 2026-12-14T21:03:22.105Z
- Приложение: com.example.mobileapp, build=2.15.0, platform=Android, os=11, device="Xiaomi Redmi 9A", ram_total_mb=2048, heap_max_mb=192
- Чувствительные данные (имя, email, IP, user_id, session_id) заменены метками: `<NAME>`, `<EMAIL>`, `<IP>`, `<USER_ID>`, `<SESSION_ID>`
- Найдено ошибок: 1 (записи WARN, ERROR, CRASH объединены в одну цепочку)

## Ошибки

### ERR-20261226-171926-01
- **Тип:** crash (цепочка: warn → error/exception → crash)
- **Шаги пользователя перед ошибкой:**
  1. Вход в приложение: `POST /api/v3/auth/login status=200`
  2. Открыт экран Product sku=SKU-30561
  3. Открыт экран WriteReview sku=SKU-30561
  4. Нажата кнопка AttachPhotos, source=device_gallery, selected=4 (выбрано 4 фото)
  5. Приложение декодирует изображения 4000x3000 ARGB_8888 (по 48000000 байт каждое, scale=1)
- **Место сбоя:** клиент (Android-приложение, экран WriteReview, `PhotoAttachAdapter`)
- **Предполагаемая причина (предположение, не подтверждённый факт):** превышение heap при декодировании полноразмерных изображений для превью без уменьшения (scale=1): каждое изображение ~48 МБ, при heap_max_mb=192 три декодирования заняли heap почти полностью, на четвёртое памяти не хватило.
- **Цепочка событий по времени и подтверждающие строки логов:**
  1. Первопричина (DEBUG):
     - `2026-12-14T21:03:20.015Z DEBUG [client] session_id=<SESSION_ID> Decoding image: size=4000x3000 config=ARGB_8888 bytes=48000000 scale=1`
     - `2026-12-14T21:03:20.640Z DEBUG [client] ... Decoding image: size=4000x3000 config=ARGB_8888 bytes=48000000 scale=1`
     - `2026-12-14T21:03:21.288Z DEBUG [client] ... Decoding image: size=4000x3000 config=ARGB_8888 bytes=48000000 scale=1`
  2. Предупреждение (WARN):
     - `2026-12-14T21:03:21.301Z WARN  [client] session_id=<SESSION_ID> Memory: heap_used_mb=176 heap_max_mb=192`
  3. Ошибка (ERROR):
     - `2026-12-14T21:03:21.940Z ERROR [client] session_id=<SESSION_ID> java.lang.OutOfMemoryError: Failed to allocate a 48000012 byte allocation with 12582912 free bytes and 12MB until OOM`
     - `at android.graphics.BitmapFactory.decodeFile(BitmapFactory.java:512)`
     - `at com.example.mobileapp.review.PhotoAttachAdapter.loadPreview(PhotoAttachAdapter.kt:57)`
     - `at com.example.mobileapp.review.PhotoAttachAdapter.onBindViewHolder(PhotoAttachAdapter.kt:41)`
  4. Последствие (CRASH):
     - `2026-12-14T21:03:22.105Z CRASH [client] session_id=<SESSION_ID> Application terminated unexpectedly: FATAL EXCEPTION main OutOfMemoryError uptime_s=36`
- **Недостающие данные для точного вывода:**
  - Логи не показывают, декодируется ли 4-е изображение или повторно одно из первых (залогировано 3 декодирования при selected=4)
  - Нет данных об освобождении/переиспользовании bitmap (recycle, кэш) и об использовании памяти до выбора фото
  - Нет информации о воспроизводимости на других устройствах/версиях ОС и при другом количестве фото
  - Неизвестен размер файлов и формат исходных фото на диске (только размеры декодированных bitmap)
  - Нет полного stack trace (приведены только 3 верхних кадра)
