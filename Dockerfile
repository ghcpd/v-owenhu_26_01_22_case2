FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY input.py .
COPY input_backup.py .

CMD ["python", "input.py"]