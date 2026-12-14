FROM python:3.12-slim
WORKDIR /app
ENV OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
RUN pip install --no-cache-dir websockets==16.1.1 \
 && mkdir /data && chown 10001:10001 /data
COPY discovery*.py profit_tape.py mission_feed.py lab_signals.py lab_book.py ./
USER 10001:10001
ENTRYPOINT ["python","-B","-u","discovery.py"]
