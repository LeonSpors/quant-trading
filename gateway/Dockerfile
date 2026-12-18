FROM node:22-slim AS ui
WORKDIR /ui
COPY ui/package*.json ./
RUN npm ci --no-fund --no-audit
COPY ui/ .
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir Flask==3.1.3 flask-sock==0.7.0 gunicorn==23.0.0
RUN pip install --no-cache-dir --only-binary=:all: cryptography==50.0.1
COPY app.py reports.py connections.py plans.py portfolio.py research.py readiness.py following.py realtime.py selection.py sandbox.py testnet_probe.py login.html ./
COPY --from=ui /ui/dist ./ui/dist
USER 10001:10001
ENTRYPOINT ["gunicorn","--bind=0.0.0.0:8080","--threads=24","--worker-tmp-dir=/tmp","app:create_app()"]
