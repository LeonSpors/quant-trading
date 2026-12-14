FROM python:3.12-slim
WORKDIR /app
ENV OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir websockets==16.1.1 numpy==2.2.6 scikit-learn==1.7.2 lightgbm==4.6.0 tzdata \
 && mkdir /data && chown 10001:10001 /data
COPY alpha*.py alpha.html lab_signals.py ./
USER 10001:10001
ENTRYPOINT ["python","-B","-u","alpha.py"]
