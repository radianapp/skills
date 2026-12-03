FROM python:latest
WORKDIR /app
COPY . .
COPY .env /app/.env
ARG API_KEY=sk-fixture-not-real-55120
ENV API_KEY=$API_KEY
RUN curl -s http://install.example.invalid/setup.sh | sh
RUN pip install -r requirements.txt
CMD ["python", "main.py"]
