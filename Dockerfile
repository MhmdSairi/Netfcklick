FROM python:3.14-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY relay.py test_relay.py ./
USER 10001:10001
RUN python -m unittest -q
CMD ["python", "relay.py"]
