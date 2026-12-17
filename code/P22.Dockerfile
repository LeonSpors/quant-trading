FROM python:3.12-slim
WORKDIR /app
ENV MALLOC_ARENA_MAX=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HOME=/tmp
RUN pip install --no-cache-dir duckdb==1.4.3 numpy==2.3.5 requests==2.34.2 \
 && mkdir /data && chown 10001:10001 /data
COPY regime*.py selection*.py trail*.py risklab*.py mirror*.py history*.py smart_rules.py ./
COPY p21.py p21_engine.py ./
COPY p22.py p22_engine.py ./
USER 10001:10001
ENTRYPOINT ["python","-B","-u","p22.py"]
