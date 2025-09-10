FROM python:3.12-slim-bullseye AS builder

RUN pip install uv

WORKDIR /app

COPY pyproject.toml /app
COPY uv.lock /app

RUN uv export --format requirements-txt --output-file requirements.txt && \
    pip install --no-cache-dir --prefix /install -r requirements.txt

FROM python:3.12-slim-bullseye AS runtime

ENV SERVER_HOST=0.0.0.0
ENV SERVER_PORT=8502

WORKDIR /app
COPY --from=builder /install /usr/local

COPY app.py /app

CMD ["/bin/sh", "-c", "streamlit run app.py --browser.gatherUsageStats false --server.address ${SERVER_HOST} --server.port ${SERVER_PORT}"]
