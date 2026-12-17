FROM python:3.11-slim
WORKDIR /runtime
ENV OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
COPY p23/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt
COPY code/ code/
COPY p23/ p23/
USER 10001:10001
ENTRYPOINT ["python", "-B", "-m", "p23.stream"]
