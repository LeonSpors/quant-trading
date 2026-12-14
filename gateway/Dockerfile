FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir Flask==3.1.3 waitress==3.0.2
COPY app.py login.html ./
USER 10001:10001
ENTRYPOINT ["waitress-serve","--listen=0.0.0.0:8080","--max-request-body-size=4096","--call","app:create_app"]
