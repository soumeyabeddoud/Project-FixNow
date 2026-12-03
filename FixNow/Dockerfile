FROM python:3.13-slim
WORKDIR /app
RUN apt-get update && apt-get install -y gcc pkg-config default-libmysqlclient-dev
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
