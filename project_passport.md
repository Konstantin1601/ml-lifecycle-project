# Project Passport

## Задача и пользователь
- Задача: классификация текста обращения в техподдержку по 4 категориям (billing, technical, account, other).
- Пользователь: оператор техподдержки.
- Вариант: В (локальная ML-модель, scikit-learn, CPU).
- Версия проекта: v1.

## Репозиторий и версии
- Репозиторий: https://github.com/Konstantin1601/ml-lifecycle-project
- Commit: bb5e4c4 (плюс последующие коммиты с документацией)
- Python: 3.11.18 (conda env ml_project)
- Основные пакеты: scikit-learn 1.4.2, pandas 2.2.2, mlflow 2.14.3, fastapi 0.111.0, joblib 1.4.2
- Данные: синтетические, генерируются `pipeline/prepare.py`, seed 42
- Eval: `eval/eval_set.jsonl` (15 кейсов)
- Модель: sklearn Pipeline (TfidfVectorizer + LinearSVC), версия v1
- Признаки/preprocessing: TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True), min_df=1

## Качество
- Главная метрика: accuracy.
- Порог выпуска: accuracy >= 0.80.
- Baseline: CountVectorizer + LogisticRegression, accuracy 0.8333, macro_f1 0.8286.
- Кандидат: TfidfVectorizer + LinearSVC, accuracy 0.9167, macro_f1 0.9143.
- Выбран: candidate.

### Два разобранных ошибочных случая
1. e10 "После обновления пишет неверный пароль, хотя я его не менял".
   Оба предсказали technical вместо account. Причина: слова "обновление" и "приложение" тянут к technical, а "пароль" редкий токен.
2. e12 "Хочу перейти на другой тариф, сколько это будет стоить".
   Baseline предсказал other вместо billing. Кандидат исправил за счёт биграммы "другой тариф".

## MLflow
- Experiment: `routing_baseline_vs_candidate`
- Runs: baseline, candidate, candidate_registered.
- Registry: `routing_model`, version 1, привязана к run.
- Артефакты: `artifacts/reports/baseline_report.json`, `candidate_report.json`, `summary.json`.
- Trace/лог: `artifacts/reports/request_logs.jsonl` (3 запроса, request_id, version, latency).

## Pipeline и Airflow
- Шаги: prepare -> evaluate -> validate -> publish.
- Команда: `python -m pipeline.run_pipeline`.
- DAG: `routing_pipeline` (`dags/pipeline_dag.py`).
- Успешный запуск: `airflow dags test routing_pipeline 2024-01-01` -> state=success.
- Заблокированный запуск: при accuracy 0.5 validate падает, publish не выполняется.
- Повторный запуск: state=success, артефакты не портятся.
- Локально Airflow запускался в WSL2 Ubuntu (Windows нативно не поддерживается).

## Сервис, контейнер, CI
- API: GET /health, GET /version, POST /predict.
- Docker: образ `routing-service:v1`, smoke-test /health и /predict пройден.
- Тесты: `pytest -v` -> 9 passed.
- CI: GitHub Actions `.github/workflows/ci.yml`, зелёный.
- Quality gate: accuracy >= 0.80, пример прохождения и блокировки в `tests/test_quality_gate.py`.

## Эксплуатация и безопасность
- Логи: request_id, version, label, latency_ms, text_len, status.
- Реакция на сбой: при падении accuracy < 0.80 на свежей выборке или росте invalid > 10% - разбор.
- Rollback: переключить MODEL_PATH/VERSION_PATH или тег образа на предыдущий, перезапустить, smoke-test.
- Ресурсы: CPU, latency < 5 мс после прогрева, платного API нет.
- Безопасность: лимит 5000 символов, пустой ввод 422, SQL-подобные строки не ломают сервис, полный текст в логи не пишется.
- Персональные данные: не используются, датасет синтетический.

## Ограничения и диагностика
- Синтетика, маленькая модель.
- Airflow только через WSL2/CI.
- Проверка: `python -m pipeline.run_pipeline`, `pytest -v`, `uvicorn app.main:app --port 8000`.