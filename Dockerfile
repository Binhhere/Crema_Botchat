FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7860

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY data/raw ./data/raw
COPY data/ingested ./data/ingested
COPY data/cache ./data/cache
COPY eval/extra_05_so_tay_nha_thau.docx ./eval/extra_05_so_tay_nha_thau.docx

RUN chmod -R a+rwX /app/data

EXPOSE 7860

CMD ["sh", "-c", "uvicorn src.server:app --host 0.0.0.0 --port ${PORT:-7860}"]
