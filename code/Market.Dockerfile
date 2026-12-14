FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir websockets==16.1.1 && mkdir /data && chown 10001:10001 /data
COPY market.py market_engine.py market_rules.py lab_book.py lab_signals.py market.html ./
USER 10001:10001
ENTRYPOINT ["python","-B","-u","market.py"]
