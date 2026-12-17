# Routing Service: ML Lifecycle Project

Учебный проект по жизненному циклу ML модели: маршрутизация обращений в техподдержку по 4 категориям (billing, technical, account, other).

## Задача и пользователь
Пользователь: оператор техподдержки.
Вход: текст обращения.
Выход: категория обращения + версия модели + request_id + latency.
Вариант: В (небольшая ML-модель на scikit-learn, CPU).

## Архитектура
- `pipeline/` - prepare, evaluate, validate, publish, run_pipeline.
- `app/` - FastAPI сервис (health, version, predict).
- `dags/` - Airflow DAG (prepare -> evaluate -> validate -> publish).
- `eval/` - eval set и рубрика.
- `tests/` - API и quality gate.
- `artifacts/` - отчёты, модель, логи.
- `mlruns/` - локальные MLflow runs.

## Требования к компьютеру
- Python 3.11, CPU, без GPU.
- Docker Desktop (опционально, для контейнера).
- WSL2 + Ubuntu (опционально, для Airflow).
- MLflow, scikit-learn, FastAPI, pandas.

## Установка
conda create -n ml_project python=3.11 -y
conda activate ml_project
pip install "setuptools<82"
pip install -r requirements.txt

## Данные и eval
- Обучающие данные: синтетика, генерируется `pipeline/prepare.py` (seed 42).
- Eval: `eval/eval_set.jsonl`, 15 кейсов (12 валидных + 3 invalid).
- Рубрика: `eval/rubric.md`, порог accuracy >= 0.80.

## Запуск pipeline
python -m pipeline.prepare
python -m pipeline.evaluate
python -m pipeline.validate
python -m pipeline.publish
# или всё сразу:
python -m pipeline.run_pipeline

## MLflow
mlflow ui
Открыть http://127.0.0.1:5000
Эксперимент `routing_baseline_vs_candidate`, модель `routing_model` version 1.

## Сервис
uvicorn app.main:app --port 8000
- GET /health
- GET /version
- POST /predict {"text": "..."}

Пример:
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d "{\"text\": \"Не могу оплатить подписку\"}"

## Тесты
pytest -v

## Docker
docker build -t routing-service:v1 .
docker run -d --name routing-test -p 8001:8000 routing-service:v1
curl http://127.0.0.1:8001/health
curl -X POST http://127.0.0.1:8001/predict -H "Content-Type: application/json" -d "{\"text\": \"Не работает синхронизация\"}"
docker stop routing-test
docker rm routing-test

## CI
GitHub Actions: `.github/workflows/ci.yml`.
Запускает prepare, evaluate, validate, publish, pytest на каждый push в main.

## Airflow (WSL2 Ubuntu)

На Windows нативно Airflow не работает (SQLite/POSIX ограничения).
Инструкция для WSL2:

```bash
python3.11 -m venv ~/airflow_venv
source ~/airflow_venv/bin/activate
pip install "apache-airflow==2.9.2" --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.9.2/constraints-3.11.txt"
pip install scikit-learn==1.4.2 pandas==2.2.2 mlflow==2.14.3 joblib==1.4.2
export AIRFLOW_HOME=~/airflow
airflow db init
airflow users create --username admin --firstname Admin --lastname User --role Admin --email admin@example.com --password admin
cp "/mnt/c/Users/MSI/Desktop/Жизненный цикл ML моделей/Проект/dags/pipeline_dag.py" ~/airflow/dags/
airflow dags test routing_pipeline 2024-01-01
```

Проверено: успешный запуск, заблокированный validate (accuracy 0.5), повторный успешный запуск.

## Наблюдение за логами
Сервис пишет JSON-логи: request_id, version, label, latency_ms, text_len, status.

## Откат (rollback)
1. Держать предыдущий тег образа (routing-service:v0) или предыдущую версию модели в MLflow Registry.
2. Поменять MODEL_PATH/VERSION_PATH или тег образа.
3. Перезапустить сервис, прогнать smoke-test (/health + один /predict).

## Известные ограничения
- Синтетические данные, модель маленькая.
- Airflow на Windows запускается только через WSL2.
- Docker Hub медленный, docker-compose для Airflow не завершён локально.
- Нет реального мониторинга, только логи и порог качества.

## Сбои и решения
- `ModuleNotFoundError: pipeline` -> запускать `python -m pipeline.xxx` из корня.
- `No module named pkg_resources` -> `pip install "setuptools<82"`.
- MLflow на Windows с `file://` -> используется `Path.resolve().as_uri()`.
- Airflow на Windows -> использовать WSL2 или CI на Linux.