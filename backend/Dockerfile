FROM python:3.12-slim AS builder

WORKDIR /build
COPY package/ package/
COPY backend/app/requirements.txt requirements.txt
RUN pip install --no-cache-dir --prefix=/install ./package -r requirements.txt

FROM python:3.12-slim

WORKDIR /app

COPY --from=builder /install/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /install/bin/uvicorn /usr/local/bin/uvicorn
COPY backend/app/ app/

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
