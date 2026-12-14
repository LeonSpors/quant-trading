FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir websockets==16.1.1 && mkdir /data && chown 10001:10001 /data
COPY evolution.py lab.py lab_signals.py lab_engine.py lab_book.py lab.html research.html lab_daily.py lab_research.py ./
USER 10001:10001
ENTRYPOINT ["python","-B","-u","lab.py","--host","0.0.0.0","--db","/data/ledger.sqlite"]
