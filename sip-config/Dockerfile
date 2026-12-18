FROM python:3.12.13-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY create_inbound.py .
COPY create_outbound.py .

CMD ["sh", "-c", "python create_inbound.py && python create_outbound.py"]