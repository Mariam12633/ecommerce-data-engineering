FROM apache/airflow:3.4.1

RUN pip install --no-cache-dir \
    "apache-airflow==3.4.1" \
    pandas \
    psycopg2-binary \
    python-dotenv