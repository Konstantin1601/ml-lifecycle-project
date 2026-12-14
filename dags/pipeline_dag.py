import os
import subprocess
from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator

if os.name == "nt":
    PROJECT_DIR = os.getenv("PROJECT_DIR", r"C:\Users\MSI\Desktop\Жизненный цикл ML моделей\Проект")
    PYTHON = os.getenv("PROJECT_PYTHON", r"C:\Users\MSI\anaconda3\envs\ml_project\python.exe")
else:
    PROJECT_DIR = os.getenv("PROJECT_DIR", "/mnt/c/Users/MSI/Desktop/Жизненный цикл ML моделей/Проект")
    PYTHON = os.getenv("PROJECT_PYTHON", "/home/msi_user/airflow_venv/bin/python")


def run_step(module: str):
    result = subprocess.run(
        [PYTHON, "-m", module],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError(f"step failed: {module}")


with DAG(
    dag_id="routing_pipeline",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["ml", "routing"],
) as dag:
    t_prepare = PythonOperator(task_id="prepare", python_callable=run_step, op_args=["pipeline.prepare"])
    t_evaluate = PythonOperator(task_id="evaluate", python_callable=run_step, op_args=["pipeline.evaluate"])
    t_validate = PythonOperator(task_id="validate", python_callable=run_step, op_args=["pipeline.validate"])
    t_publish = PythonOperator(task_id="publish", python_callable=run_step, op_args=["pipeline.publish"])

    t_prepare >> t_evaluate >> t_validate >> t_publish