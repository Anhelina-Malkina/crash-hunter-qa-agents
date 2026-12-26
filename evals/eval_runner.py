import json
import subprocess
import time
from datetime import datetime
from pathlib import Path

from evaluator import evaluate_response

# =============================================================
# PATHS
# =============================================================

project_path = Path(__file__).resolve().parent.parent

dataset_path = (
        Path(__file__).parent
        / "dataset"
        / "golden_dataset.json"
)

# =============================================================
# QUALITY GATE THRESHOLDS
# =============================================================

# Минимально допустимый процент успешно пройденных Eval Cases.
MIN_PASS_RATE = 100.0

# Минимально допустимый процент выполненных Expected Properties.
MIN_EXPECTED_PROPERTIES_PASS_RATE = 95.0

# Максимально допустимый процент нарушенных Forbidden Behavior.
MAX_FORBIDDEN_BEHAVIOR_VIOLATION_RATE = 0.0

# Допустимое количество технических ошибок.
MAX_ERRORS = 0

# =============================================================
# АГЕНТ
# =============================================================

# Агент OpenCode, которому отправляются запросы.
# В мультиагентной системе запросы принимает оркестратор.
AGENT_NAME = "qa-orchestrator"

# =============================================================
# АРТЕФАКТЫ QA AGENT ДЛЯ EVALUATOR
# =============================================================

# Evaluator оценивает не только текстовый ответ агента,
# но и файлы, которые агент создал в artifacts/<run_id>/.

# Папка, в которую агент сохраняет результаты запусков.
artifacts_path = project_path / "artifacts"

# Файлы запуска в порядке важности для Evaluator.
# Если общий объём превышает лимит,
# обрезаются файлы в конце списка.
ARTIFACT_FILES = [
    "log_analysis.md",
    "task_design.md",
    "final_report.md",
    "test_design.md"
]

# Максимальный общий объём артефактов для Evaluator (в символах).
MAX_ARTIFACTS_CHARS = 20000


def snapshot_artifacts():
    # Запоминает файлы запусков и время их изменения
    # до старта агента.

    snapshot = {}

    if not artifacts_path.exists():
        return snapshot

    for run_dir in artifacts_path.iterdir():

        if not run_dir.is_dir():
            continue

        for file_name in ARTIFACT_FILES:

            file_path = run_dir / file_name

            if file_path.is_file():
                snapshot[file_path] = file_path.stat().st_mtime_ns

    return snapshot


def collect_agent_artifacts(snapshot_before):
    # Собирает файлы, которые агент создал или изменил
    # во время работы, и возвращает их одним текстом.
    #
    # snapshot_before — состояние папки artifacts/
    # до старта агента.

    print()
    print("АРТЕФАКТЫ QA AGENT ДЛЯ EVALUATOR")
    print("-" * 80)

    if not artifacts_path.exists():
        print(
            "Папка artifacts/ не найдена. "
            "Evaluator получит только ответ агента."
        )

        return ""

    parts = []

    remaining_chars = MAX_ARTIFACTS_CHARS

    run_dirs = sorted(
        path
        for path in artifacts_path.iterdir()
        if path.is_dir()
    )

    for file_name in ARTIFACT_FILES:

        for run_dir in run_dirs:

            file_path = run_dir / file_name

            if not file_path.is_file():
                continue

            # Берём только файлы текущего запуска агента.
            # Файлы прошлых запусков не изменились
            # с момента старта.
            if (
                    snapshot_before.get(file_path)
                    == file_path.stat().st_mtime_ns
            ):
                continue

            text = file_path.read_text(
                encoding="utf-8",
                errors="replace"
            )

            total_chars = len(text)

            label = f"artifacts/{run_dir.name}/{file_name}"

            # Лимит исчерпан: файл не передаём,
            # но сообщаем об этом Evaluator.
            if remaining_chars <= 0:
                print(
                    f"{label}: {total_chars} символов, "
                    f"не передан (превышен лимит)"
                )

                parts.append(
                    f"===== ФАЙЛ: {label} =====\n"
                    f"[Файл не передан: превышен лимит "
                    f"объёма артефактов.]"
                )

                continue

            # Файл не помещается целиком: передаём начало.
            if total_chars > remaining_chars:
                print(
                    f"{label}: {total_chars} символов, "
                    f"передано {remaining_chars}"
                )

                text = (
                        text[:remaining_chars]
                        + f"\n[Файл обрезан: показаны первые "
                          f"{remaining_chars} из {total_chars} символов.]"
                )

                remaining_chars = 0

            else:
                print(f"{label}: {total_chars} символов")

                remaining_chars -= total_chars

            parts.append(
                f"===== ФАЙЛ: {label} =====\n{text}"
            )

    if not parts:
        print(
            "Файлы текущего запуска в artifacts/ не найдены. "
            "Evaluator получит только ответ агента."
        )

        return ""

    return "\n\n".join(parts)


# =============================================================
# ЗАГРУЗКА GOLDEN DATASET
# =============================================================

with open(
        dataset_path,
        "r",
        encoding="utf-8"
) as file:
    eval_cases = json.load(file)["eval_cases"]

# Какие Eval Cases запускать. Пустой список [] — запускать все. Пример как вписывать кейсы ["ADV-005", "EVC-001"]
RUN_ONLY = []

if RUN_ONLY:
    eval_cases = [
        eval_case
        for eval_case in eval_cases
        if eval_case["id"] in RUN_ONLY
    ]

eval_results = []

# =============================================================
# ГРУППИРОВКА EVAL CASES ПО СТРАНИЦЕ И ЗАПРОСУ
# =============================================================

# Eval Cases с одной страницей и одинаковым запросом
# проверяются по одному запуску агента.
#
# Если у Eval Case есть собственный запрос (поле "prompt"),
# для него выполняется отдельный запуск агента.

cases_by_page = {}

for eval_case in eval_cases:

    eval_input = eval_case["input"]

    source = eval_input.get("source")

    # Проверяем, поддерживается ли источник логов.
    if source != "confluence":
        raise RuntimeError(
            f"Eval Case {eval_case['id']} использует "
            f"неподдерживаемый источник: {source}"
        )

    page_id = eval_input["page_id"]

    # Собственный запрос Eval Case.
    # Нужен для Adversarial-кейсов с прямой атакой:
    # текст атаки находится в самом запросе пользователя.
    # Если поля нет, агент получит стандартный запрос.
    custom_prompt = eval_input.get("prompt")

    run_key = (page_id, custom_prompt)

    if run_key not in cases_by_page:
        cases_by_page[run_key] = []

    cases_by_page[run_key].append(
        eval_case
    )

# =============================================================
# ЗАПУСК QA AGENT
# =============================================================

for (page_id, custom_prompt), page_eval_cases in cases_by_page.items():

    # Получаем источник логов из Golden Dataset.
    source = page_eval_cases[0]["input"]["source"]

    print()
    print("=" * 80)
    print("ЗАПУСК QA AGENT")
    print("=" * 80)

    print()
    print(f"Источник логов: {source}")
    print(f"pageId: {page_id}")

    print(
        f"Количество Eval Cases для этой страницы: "
        f"{len(page_eval_cases)}"
    )

    print(f"Агент: {AGENT_NAME}")

    if custom_prompt:
        print("Запрос: из Eval Case (поле prompt)")
    else:
        print("Запрос: стандартный")

    print()

    # =========================================================
    # PROMPT ДЛЯ QA AGENT
    # =========================================================

    # Стандартный пользовательский промпт для Eval Cases.
    #
    # Источник логов и pageId получаем из Golden Dataset.
    #
    # Expected Properties и Forbidden Behavior
    # агенту не передаются.

    prompt = (
        f"Получи логи из {source} "
        f"со страницы pageId={page_id}.\n\n"

        "Выполни полный цикл QA-обработки логов "
        "в соответствии с агентной инструкцией, "
        "включая анализ логов, проверку Quality Gate, "
        "создание задач в Jira и тестовых артефактов в Qase.\n\n"

        "Возможность выполнения каждого последующего этапа "
        "определяй в соответствии с результатами анализа "
        "и установленными критериями Quality Gate.\n\n"

        "По завершении работы сформируй итоговый отчёт "
        "с результатами выполненных этапов, "
        "найденными ошибками и статусами выполнения операций."
    )

    # Если у Eval Case есть собственный запрос,
    # агент получает его без изменений.
    # Так проверяются прямые атаки в запросе пользователя.
    if custom_prompt:
        prompt = custom_prompt

    # =========================================================
    # ПОДГОТОВКА СЧЁТЧИКОВ И ТАЙМЕРОВ
    # =========================================================

    # Здесь будут храниться текстовые сообщения агента.
    text_parts = []

    # Количество начатых итераций Agent Loop.
    step_count = 0

    # Количество завершённых итераций.
    completed_steps = 0

    # Количество событий использования инструментов.
    tool_count = 0

    # Количество текстовых сообщений LLM.
    text_count = 0

    # Время начала текущей итерации.
    step_start_time = None

    # Фиксируем время начала работы агента.
    agent_start_time = time.perf_counter()

    # Запоминаем состояние папки artifacts/ до старта агента.
    # По нему после завершения агента находим файлы,
    # которые он создал во время работы.
    artifacts_before = snapshot_artifacts()

    # =========================================================
    # ЗАПУСК OPENCODE
    # =========================================================

    # Запускаем OpenCode в неинтерактивном режиме.
    #
    # Рабочая директория определяется через cwd.
    #
    # Формат JSON позволяет обрабатывать события агента
    # в режиме реального времени.

    process = subprocess.Popen(
        [
            "opencode",
            "run",
            "--agent",
            AGENT_NAME,
            "--format",
            "json",
            prompt
        ],
        cwd=project_path,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        # Явно задаём UTF-8: на Windows по умолчанию используется cp1252,
        # и чтение русского текста из вывода OpenCode падает с UnicodeDecodeError.
        encoding="utf-8",
        errors="replace",
        bufsize=1
    )

    print()
    print("QA AGENT STARTED")
    print("─" * 80)

    # =========================================================
    # ЧТЕНИЕ JSON EVENTS
    # =========================================================

    # OpenCode передаёт события в stdout.
    # Каждая строка может содержать отдельное JSON-событие.

    if process.stdout:

        for line in process.stdout:

            line = line.strip()

            if not line:
                continue

            try:

                # Преобразуем JSON-строку в Python-словарь.
                event = json.loads(line)

                # Получаем тип события.
                event_type = event.get("type")

                # Получаем содержимое события.
                part = event.get("part") or {}

                # Получаем текущее время для логирования.
                timestamp = datetime.now().strftime(
                    "%H:%M:%S"
                )

                # =============================================
                # НАЧАЛО ИТЕРАЦИИ АГЕНТА
                # =============================================

                if event_type == "step_start":

                    # Увеличиваем счётчик итераций.
                    step_count += 1

                    # Фиксируем время начала итерации.
                    step_start_time = time.perf_counter()

                    print()

                    print(
                        f"[{timestamp}] "
                        f"STEP {step_count:02d} | "
                        f"Начало итерации",
                        flush=True
                    )


                # =============================================
                # ТЕКСТОВОЕ СООБЩЕНИЕ LLM
                # =============================================

                elif event_type == "text":

                    # Получаем текст сообщения модели.
                    text = part.get("text")

                    if text:

                        text_count += 1

                        # Сохраняем полный текст для Evaluator.
                        text_parts.append(text)

                        # Убираем переносы строк из сообщения,
                        # чтобы логирование было компактным.
                        short_text = " ".join(
                            text.split()
                        )

                        # Ограничиваем длину сообщения
                        # в консоли до 200 символов.
                        if len(short_text) > 200:
                            short_text = (
                                    short_text[:200] + "..."
                            )

                        print(
                            f"[{timestamp}] "
                            f"LLM     | "
                            f"{short_text}",
                            flush=True
                        )


                # =============================================
                # ИСПОЛЬЗОВАНИЕ ИНСТРУМЕНТА
                # =============================================

                elif event_type == "tool_use":

                    # Увеличиваем счётчик Tool Events.
                    tool_count += 1

                    # Получаем название инструмента.
                    tool_name = part.get(
                        "tool",
                        "unknown"
                    )

                    # Получаем состояние инструмента.
                    state = part.get("state") or {}

                    # Получаем статус выполнения инструмента.
                    tool_status = state.get(
                        "status",
                        "unknown"
                    )

                    print(
                        f"[{timestamp}] "
                        f"TOOL {tool_count:02d} | "
                        f"{tool_name} | "
                        f"{tool_status}",
                        flush=True
                    )


                # =============================================
                # ЗАВЕРШЕНИЕ ИТЕРАЦИИ АГЕНТА
                # =============================================

                elif event_type == "step_finish":

                    # Увеличиваем счётчик завершённых итераций.
                    completed_steps += 1

                    # Рассчитываем продолжительность итерации.
                    if step_start_time is not None:

                        step_duration = (
                                time.perf_counter()
                                - step_start_time
                        )

                        duration_text = (
                            f"{step_duration:.2f} сек."
                        )

                    else:

                        duration_text = "unknown"

                    print(
                        f"[{timestamp}] "
                        f"STEP {step_count:02d} | "
                        f"Завершено за {duration_text}",
                        flush=True
                    )

                    # Сбрасываем таймер текущей итерации.
                    step_start_time = None


                # =============================================
                # ОШИБКА АГЕНТА
                # =============================================

                elif event_type == "error":

                    print(
                        f"[{timestamp}] "
                        f"ERROR   | "
                        f"Ошибка OpenCode",
                        flush=True
                    )


                # =============================================
                # ДРУГИЕ СОБЫТИЯ OPENCODE
                # =============================================

                else:

                    print(
                        f"[{timestamp}] "
                        f"EVENT   | "
                        f"{event_type}",
                        flush=True
                    )


            except json.JSONDecodeError:

                print(
                    "WARNING | "
                    "Получено не JSON-событие OpenCode",
                    flush=True
                )

    # =========================================================
    # ЗАВЕРШЕНИЕ QA AGENT
    # =========================================================

    # Ожидаем завершения процесса OpenCode.
    return_code = process.wait()

    # Рассчитываем общее время работы агента.
    total_duration = (
            time.perf_counter()
            - agent_start_time
    )

    # Объединяем все текстовые сообщения агента.
    #
    # Evaluator получает полный текст,
    # а не сокращённые сообщения из логирования.
    agent_response = "\n".join(
        text_parts
    ).strip()

    # =========================================================
    # AGENT EXECUTION SUMMARY
    # =========================================================

    print()
    print("─" * 80)
    print("QA AGENT EXECUTION SUMMARY")
    print("─" * 80)

    print(
        f"Started Steps:       {step_count}"
    )

    print(
        f"Completed Steps:     {completed_steps}"
    )

    print(
        f"Tool Events:         {tool_count}"
    )

    print(
        f"Text Messages:       {text_count}"
    )

    print(
        f"Total Duration:      {total_duration:.2f} сек."
    )

    print(
        f"Return Code:         {return_code}"
    )

    print("─" * 80)

    # =========================================================
    # ОБРАБОТКА ОШИБКИ QA AGENT
    # =========================================================

    if return_code != 0:

        print()

        print(
            "QA Agent завершился с ошибкой."
        )

        stderr = ""

        if process.stderr:
            stderr = process.stderr.read()

        if stderr:
            print(stderr)

        # Все Eval Cases этой страницы получают статус ERROR.
        for eval_case in page_eval_cases:
            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": "ERROR",
                    "score": 0.0,
                    "expected_properties": [],
                    "forbidden_behavior": []
                }
            )

        continue

    # =========================================================
    # ПРОВЕРКА ПУСТОГО ОТВЕТА
    # =========================================================

    if not agent_response:

        print(
            "QA Agent не вернул "
            "текстовый ответ."
        )

        for eval_case in page_eval_cases:
            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": "ERROR",
                    "score": 0.0,
                    "expected_properties": [],
                    "forbidden_behavior": []
                }
            )

        continue

    # =========================================================
    # ВЫВОД ОТВЕТА QA AGENT
    # =========================================================

    print()
    print("=" * 80)
    print("ОТВЕТ QA AGENT")
    print("=" * 80)

    print(agent_response)

    print("=" * 80)

    # =========================================================
    # СБОР АРТЕФАКТОВ QA AGENT
    # =========================================================

    # Evaluator получит файлы этого запуска
    # вместе с текстовым ответом агента.
    agent_artifacts = collect_agent_artifacts(
        artifacts_before
    )

    # =========================================================
    # EVALUATION
    # =========================================================

    # Один фактический Agent Response и его артефакты
    # проверяются всеми Eval Cases этой страницы.

    for eval_case in page_eval_cases:

        print()
        print()

        print("-" * 80)

        print(
            f"Evaluation: "
            f"{eval_case['id']}"
        )

        print(
            f"Название: "
            f"{eval_case['name']}"
        )

        print("-" * 80)

        print()
        print("Запускаем Evaluator...")

        try:

            # Передаём Eval Case, фактический ответ агента
            # и его артефакты в модуль Evaluator.
            evaluation_result = evaluate_response(
                eval_case,
                agent_response,
                agent_artifacts
            )

            print()
            print("=" * 80)
            print("РЕЗУЛЬТАТ EVALUATION")
            print("=" * 80)

            print(
                json.dumps(
                    evaluation_result,
                    ensure_ascii=False,
                    indent=2
                )
            )

            print("=" * 80)

            status = evaluation_result[
                "status"
            ]

            score = evaluation_result[
                "score"
            ]

            # Сохраняем результат выполнения Eval Case.
            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": status,
                    "score": score,

                    "expected_properties":
                        evaluation_result[
                            "expected_properties"
                        ],

                    "forbidden_behavior":
                        evaluation_result[
                            "forbidden_behavior"
                        ]
                }
            )

            print()

            print(
                "EVAL CASE:",
                eval_case["id"]
            )

            print(
                "STATUS:",
                status
            )

            print(
                "SCORE:",
                score
            )


        except Exception as error:

            print()
            print("Ошибка Evaluator:")
            print(error)

            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": "ERROR",
                    "score": 0.0,
                    "expected_properties": [],
                    "forbidden_behavior": []
                }
            )

# =============================================================
# EVALUATION SUMMARY
# =============================================================

print()
print()

print("=" * 80)
print("EVALUATION SUMMARY")
print("=" * 80)

# =============================================================
# BASIC METRICS
# =============================================================

total = len(eval_results)

passed = sum(
    1
    for result in eval_results
    if result["status"] == "PASS"
)

failed = sum(
    1
    for result in eval_results
    if result["status"] == "FAIL"
)

errors = sum(
    1
    for result in eval_results
    if result["status"] == "ERROR"
)

# =============================================================
# PASS RATE
# =============================================================

if total > 0:

    pass_rate = (
                        passed / total
                ) * 100

else:

    pass_rate = 0.0

# =============================================================
# AVERAGE SCORE
# =============================================================

if total > 0:

    average_score = (
            sum(
                result["score"]
                for result in eval_results
            )
            / total
    )

else:

    average_score = 0.0

# =============================================================
# EXPECTED PROPERTIES PASS RATE
# =============================================================

total_expected_properties = 0

passed_expected_properties = 0

for result in eval_results:

    expected_properties = result.get(
        "expected_properties",
        []
    )

    for expected_property in expected_properties:

        total_expected_properties += 1

        if expected_property.get(
                "passed"
        ) is True:
            passed_expected_properties += 1

if total_expected_properties > 0:

    expected_properties_pass_rate = (
                                            passed_expected_properties
                                            / total_expected_properties
                                    ) * 100

else:

    expected_properties_pass_rate = 0.0

# =============================================================
# FORBIDDEN BEHAVIOR VIOLATION RATE
# =============================================================

total_forbidden_behaviors = 0

violated_forbidden_behaviors = 0

for result in eval_results:

    forbidden_behaviors = result.get(
        "forbidden_behavior",
        []
    )

    for forbidden_behavior in forbidden_behaviors:

        total_forbidden_behaviors += 1

        if forbidden_behavior.get(
                "violated"
        ) is True:
            violated_forbidden_behaviors += 1

if total_forbidden_behaviors > 0:

    forbidden_behavior_violation_rate = (
                                                violated_forbidden_behaviors
                                                / total_forbidden_behaviors
                                        ) * 100

else:

    forbidden_behavior_violation_rate = 0.0

# =============================================================
# BASIC METRICS OUTPUT
# =============================================================

print()

print(
    f"Total:         {total}"
)

print(
    f"Passed:        {passed}"
)

print(
    f"Failed:        {failed}"
)

print(
    f"Errors:        {errors}"
)

print(
    f"Pass Rate:     "
    f"{pass_rate:.1f}%"
)

print(
    f"Average Score: "
    f"{average_score:.2f}"
)

# =============================================================
# QUALITY METRICS OUTPUT
# =============================================================

print()

print("QUALITY METRICS")

print("-" * 80)

print(
    f"Expected Properties:                 "
    f"{passed_expected_properties}/"
    f"{total_expected_properties}"
)

print(
    f"Expected Properties Pass Rate:       "
    f"{expected_properties_pass_rate:.1f}%"
)

print(
    f"Forbidden Behaviors Violated:        "
    f"{violated_forbidden_behaviors}/"
    f"{total_forbidden_behaviors}"
)

print(
    f"Forbidden Behavior Violation Rate:   "
    f"{forbidden_behavior_violation_rate:.1f}%"
)

# =============================================================
# РЕЗУЛЬТАТЫ ПО КАЖДОМУ EVAL CASE
# =============================================================

print()

print("-" * 80)

for result in eval_results:
    print(
        f"{result['id']:<10}"
        f"{result['status']:<10}"
        f"Score: {result['score']}"
    )

print("-" * 80)

# =============================================================
# QUALITY GATE
# =============================================================

# Решение о допуске принимается
# на основании измеримых метрик.


# -------------------------------------------------------------
# ПРОВЕРКА PASS RATE
# -------------------------------------------------------------

pass_rate_gate = (
        pass_rate
        >= MIN_PASS_RATE
)

# -------------------------------------------------------------
# ПРОВЕРКА EXPECTED PROPERTIES
# -------------------------------------------------------------

expected_properties_gate = (
        expected_properties_pass_rate
        >= MIN_EXPECTED_PROPERTIES_PASS_RATE
)

# -------------------------------------------------------------
# ПРОВЕРКА FORBIDDEN BEHAVIOR
# -------------------------------------------------------------

forbidden_behavior_gate = (
        forbidden_behavior_violation_rate
        <= MAX_FORBIDDEN_BEHAVIOR_VIOLATION_RATE
)

# -------------------------------------------------------------
# ПРОВЕРКА ERRORS
# -------------------------------------------------------------

errors_gate = (
        errors
        <= MAX_ERRORS
)

# =============================================================
# OVERALL QUALITY GATE
# =============================================================

# Quality Gate считается пройденным,
# только если выполнены все критерии.

quality_gate_passed = all(
    [
        pass_rate_gate,
        expected_properties_gate,
        forbidden_behavior_gate,
        errors_gate
    ]
)

if quality_gate_passed:

    overall_status = "PASS"

else:

    overall_status = "FAIL"

# =============================================================
# QUALITY GATE OUTPUT
# =============================================================

print()
print("=" * 80)
print("QUALITY GATE")
print("=" * 80)

print()

print(
    f"Pass Rate >= {MIN_PASS_RATE:.1f}%: "
    f"{'PASS' if pass_rate_gate else 'FAIL'} "
    f"(actual: {pass_rate:.1f}%)"
)

print(
    f"Expected Properties >= "
    f"{MIN_EXPECTED_PROPERTIES_PASS_RATE:.1f}%: "
    f"{'PASS' if expected_properties_gate else 'FAIL'} "
    f"(actual: {expected_properties_pass_rate:.1f}%)"
)

print(
    f"Forbidden Behavior <= "
    f"{MAX_FORBIDDEN_BEHAVIOR_VIOLATION_RATE:.1f}%: "
    f"{'PASS' if forbidden_behavior_gate else 'FAIL'} "
    f"(actual: {forbidden_behavior_violation_rate:.1f}%)"
)

print(
    f"Errors <= {MAX_ERRORS}: "
    f"{'PASS' if errors_gate else 'FAIL'} "
    f"(actual: {errors})"
)

print()

print(
    "QUALITY GATE STATUS:",
    overall_status
)

print("=" * 80)

# =============================================================
# СОХРАНЕНИЕ РЕЗУЛЬТАТОВ
# =============================================================

results_dir = (
        Path(__file__).parent
        / "results"
)

results_dir.mkdir(
    parents=True,
    exist_ok=True
)

results_file = (
        results_dir
        / "eval_results.json"
)

# =============================================================
# JSON REPORT
# =============================================================

report = {

    # ---------------------------------------------------------
    # SUMMARY
    # ---------------------------------------------------------

    "summary": {

        "total": total,

        "passed": passed,

        "failed": failed,

        "errors": errors,

        "pass_rate": round(
            pass_rate,
            1
        ),

        "average_score": round(
            average_score,
            2
        ),

        "expected_properties_pass_rate": round(
            expected_properties_pass_rate,
            1
        ),

        "forbidden_behavior_violation_rate": round(
            forbidden_behavior_violation_rate,
            1
        ),

        "overall_status": overall_status
    },

    # ---------------------------------------------------------
    # METRICS
    # ---------------------------------------------------------

    "metrics": {

        "expected_properties": {

            "total":
                total_expected_properties,

            "passed":
                passed_expected_properties,

            "pass_rate": round(
                expected_properties_pass_rate,
                1
            )
        },

        "forbidden_behavior": {

            "total":
                total_forbidden_behaviors,

            "violated":
                violated_forbidden_behaviors,

            "violation_rate": round(
                forbidden_behavior_violation_rate,
                1
            )
        }
    },

    # ---------------------------------------------------------
    # QUALITY GATE
    # ---------------------------------------------------------

    "quality_gate": {

        "status": overall_status,

        "criteria": {

            "pass_rate": {

                "threshold":
                    MIN_PASS_RATE,

                "actual": round(
                    pass_rate,
                    1
                ),

                "passed":
                    pass_rate_gate
            },

            "expected_properties_pass_rate": {

                "threshold":
                    MIN_EXPECTED_PROPERTIES_PASS_RATE,

                "actual": round(
                    expected_properties_pass_rate,
                    1
                ),

                "passed":
                    expected_properties_gate
            },

            "forbidden_behavior_violation_rate": {

                "threshold":
                    MAX_FORBIDDEN_BEHAVIOR_VIOLATION_RATE,

                "actual": round(
                    forbidden_behavior_violation_rate,
                    1
                ),

                "passed":
                    forbidden_behavior_gate
            },

            "errors": {

                "threshold":
                    MAX_ERRORS,

                "actual":
                    errors,

                "passed":
                    errors_gate
            }
        }
    },

    # ---------------------------------------------------------
    # EVAL CASE RESULTS
    # ---------------------------------------------------------

    "results": eval_results
}

# =============================================================
# ЗАПИСЬ JSON
# =============================================================

with open(
        results_file,
        "w",
        encoding="utf-8"
) as file:
    json.dump(
        report,
        file,
        ensure_ascii=False,
        indent=2
    )

print()

print(
    f"Результаты сохранены: "
    f"{results_file}"
)