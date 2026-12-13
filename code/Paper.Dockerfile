FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir websockets==16.1.1 && mkdir /data && chown 10001:10001 /data
COPY paper.py paper_core.py paper_feed.py paper.html ./
USER 10001:10001
ENTRYPOINT ["python","-B","-u","paper.py","--host","0.0.0.0","--db","/data/account.db"]
