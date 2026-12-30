FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    APP_MODE=personal

WORKDIR /app

COPY personal/requirements.txt /app/personal/requirements.txt
RUN pip install --no-cache-dir -r /app/personal/requirements.txt

COPY personal/ /app/personal/
COPY web/dist/ /app/web/dist/

RUN mkdir -p /app/data /app/workspace

EXPOSE 8000

CMD ["uvicorn", "personal.app:app", "--host", "0.0.0.0", "--port", "8000"]
