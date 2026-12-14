FROM python:3.12-slim
WORKDIR /app
RUN mkdir /data && chown 10001:10001 /data
COPY insight*.py lab_signals.py ./
USER 10001:10001
ENTRYPOINT ["python","-B","-u","insight.py"]
