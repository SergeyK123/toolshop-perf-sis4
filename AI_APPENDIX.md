# AI Appendix (AI Policy Level 1: Allowed, with Disclosure)

**Tool:** ChatGPT — GPT-6 (exact model version as displayed in Prompt.md: verify if required)  
**Date:** 2026-12-01

## 1. Prompts (verbatim)

Ты — Senior Performance QA Engineer с опытом более 8 лет в нагрузочном тестировании веб-приложений, использовании Python и Locust, анализе производительности и подготовке технических отчётов.

Твоя задача — выполнить SIS 4: Simple Performance Test.

Используй Python и Locust. В качестве тестируемой системы используй локальное приложение `target.py`, запущенное на `127.0.0.1`. Не проводи нагрузочное тестирование публичных сайтов или систем без разрешения.

Необходимо:

1. Подготовить и настроить локальное приложение для нагрузочного тестирования.
2. Разработать сценарии нагрузки в Locust с учётом количества пользователей, частоты запросов и времени ожидания.
3. Сформулировать требования к производительности (p95, p99, error rate и длительность теста).
4. Провести тестирование минимум на трёх уровнях нагрузки.
5. Сохранить результаты в CSV и проанализировать throughput, p50, p95, p99 и процент ошибок.
6. Сделать предварительный прогноз производительности до запуска тестов и сравнить его с фактическими результатами.
7. Подготовить итоговый отчёт с таблицами, выводами, выявленной точкой насыщения системы (knee) и рекомендациями.

Создай понятную структуру проекта, README с инструкциями запуска и сохрани все необходимые файлы в репозитории.

Работай последовательно, предоставляй полный код файлов и команды для macOS. Не выдумывай результаты измерений. Все выводы должны основываться на фактических данных. Особое внимание удели корректной интерпретации процентилей и объяснению разницы между теоретической и измеренной производительностью.

## 2. Raw output

The original AI-generated output was committed to Git before making further changes.

**Git commit:** `b6abd62`  
**Commit message:** `AI output, unedited`

The initial repository contained:

- `target.py`
- `workload.py`
- `locustfile.py`
- `predict.py`
- `run_levels.py`
- `analyze.py`
- `README.md`
- `PREDICTION.md`
- `REPORT.md`
- `AI_APPENDIX.md`
- `requirements.txt`
- `.gitignore`

The original AI-generated files are preserved in the Git history and can be reviewed using:

`git show b6abd62`

## 3. What I changed and why

| File | Change | Why |
|---|---|---|
| `PREDICTION.md` | Updated the preliminary performance prediction and documented the assumptions before running the tests. | To establish an independent theoretical baseline for comparison with actual measurements. |
| `params.env` | Added configuration parameters: `WORKERS=4`, `FAST_SECONDS=0.02`, `SLOW_SECONDS=0.20`. | To make workload parameters configurable and consistent across test runs. |
| `results/` | Generated CSV files and logs from the actual performance tests. | To preserve measurement data for analysis and reporting. |

The prediction was committed before the test execution:

- Commit: `503230b`
- Commit message: `Prediction before the run`
- Date: `2026-12-01 13:27:41 +0500`

## 4. What I checked myself

| Check | Result |
|---|---|
| I computed the prediction by hand before looking at `predict.py`. | The theoretical model was documented and committed before testing. The independent manual calculation still needs to be verified. |
| I read `analyze.py`: no percentile is averaged across rows or runs. | Needs direct source-code verification. |
| Every number in `REPORT.md` is copied from `results/*.csv`, not from a model's summary. | The test results were exported to CSV and processed by `analyze.py`. The final report-to-CSV correspondence should be checked directly. |
| I compared the sample sizes (Request Count) of the levels I discuss. | Checked the request counts in the first test run: 3,358; 6,431; 7,708; 7,999; and 7,538 requests respectively. |
| `results/conditions.txt` is complete . | Not complete yet. The actual background workload, power and VPN conditions must be documented. |

## 5. Errors of the AI that I found

During the execution and verification of the generated project, I encountered several problems:

**1. Port conflict during application startup.**

The first execution failed with:

`OSError: [Errno 48] Address already in use`

I checked port 8000 using `lsof -i :8000` and found that another Python process was already listening on it. I identified the process and stopped it using its actual PID. After that, the port became available.

**2. Incorrect Python environment during the initial setup.**

The first Locust execution returned:

`No module named locust`

The problem was caused by using a different Python environment from the one where Locust was installed. I checked the interpreter path using `sys.executable` and used the project's virtual environment explicitly.

**3. Incorrect working directory.**

The installation command initially failed with:

`Could not open requirements file: [Errno 2] No such file or directory: 'requirements.txt'`

The command was executed from the wrong directory. I corrected the working directory to the project folder before continuing.

**4. Incorrect use of the PID placeholder.**

The command `kill <PID>` caused a shell syntax error because the placeholder was entered literally instead of being replaced with the actual process ID. I corrected this by using the actual PID obtained from `lsof`.

These issues were identified through terminal output and command-line diagnostics rather than assumptions.

After correcting the environment and port conflicts, I successfully executed the performance tests at five load levels: 40, 80, 110, 140 and 200 concurrent users.

The first successful run produced the following aggregated results:

| Users | Requests | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Error rate |
|---:|---:|---:|---:|---:|---:|---:|
| 40 | 3,358 | 38.1 | 28 | 210 | 210 | 0.00% |
| 80 | 6,431 | 74.6 | 34 | 220 | 300 | 0.00% |
| 110 | 7,708 | 91.5 | 180 | 430 | 590 | 0.00% |
| 140 | 7,999 | 96.1 | 450 | 720 | 880 | 0.00% |
| 200 | 7,538 | 94.1 | 1,100 | 1,500 | 1,600 | 0.00% |

The results show that throughput stopped increasing significantly at higher concurrency levels, while response times increased considerably. This indicates performance saturation.

The test results also demonstrated that a zero error rate does not necessarily mean that the system meets performance expectations: requests can still succeed while taking significantly longer to complete.

