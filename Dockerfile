FROM --platform=linux/arm64 python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY alert.py .

CMD ["python", "alert.py", "--source", "upbit", "--interval", "60", "--lower", "100000000"]
