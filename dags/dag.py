from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import requests
import pandas as pd
from sqlalchemy import create_engine

# Konfigurasi Dasar
API_URL = "http://host.docker.internal:8000/ambil-data"
DB_CONN = "postgresql://airflow:airflow@postgres:5432/airflow" # Sesuaikan koneksi DB


def fetch_api_data():
    response = requests.get(API_URL)
    if response.status_code == 200:
        return response.json()['articles']
    else:
        raise Exception("Gagal mengambil data dari API")

def transform_data(ti):
    # Mengambil data dari task sebelumnya (XComs)
    raw_data = ti.xcom_pull(task_ids='fetch_data')
    df = pd.DataFrame(raw_data)
    
    # Data Cleaning: Lowercase Author & Hapus "By"
    df['author'] = df['author'].str.replace('By', '', case=False).str.strip().str.lower()
    
    # Perbaikan Error: Ubah Timestamp menjadi String agar bisa di-serialize oleh XCom
    df['scraped_at'] = pd.to_datetime(df['scraped_at']).dt.strftime('%Y-%m-%d %H:%M:%S')
    
    return df.to_dict('records')

def load_to_db(ti):
    final_data = ti.xcom_pull(task_ids='transform_data')
    df = pd.DataFrame(final_data)
    
    engine = create_engine(DB_CONN)
    # Simpan ke tabel 'wired_articles'
    df.to_sql('wired_articles', engine, if_exists='append', index=False)

# Definisi DAG
with DAG(
    dag_id='A_pipeline_wired_news',
    start_date=datetime(2026, 4, 23),
    schedule='@daily',
    catchup=False
) as dag:

    task_fetch = PythonOperator(
        task_id='fetch_data',
        python_callable=fetch_api_data
    )

    task_transform = PythonOperator(
        task_id='transform_data',
        python_callable=transform_data
    )

    task_load = PythonOperator(
        task_id='load_to_db',
        python_callable=load_to_db
    )

    # Alur Kerja Pipeline
    task_fetch >> task_transform >> task_load