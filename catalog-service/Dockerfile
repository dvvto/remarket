FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt

COPY src/main/resources/openapi/ ./src/main/resources/openapi/

COPY generate_models.sh ./
RUN chmod +x generate_models.sh

RUN ./generate_models.sh

COPY app/ ./app/

EXPOSE 8001

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]