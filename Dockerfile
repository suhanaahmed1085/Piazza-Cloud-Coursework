FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN mkdir -p /data

COPY piazza_app ./piazza_app

EXPOSE 8000

CMD ["uvicorn", "piazza_app.main:app", "--host", "0.0.0.0", "--port", "8000"]

