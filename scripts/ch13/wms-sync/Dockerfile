FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
ENV DB_HOST=portal-db.internal
CMD ["python", "sync.py"]
