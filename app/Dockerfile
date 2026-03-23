FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1

EXPOSE 8503

# Configurazione per test locale con porta 8503
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8503"]
