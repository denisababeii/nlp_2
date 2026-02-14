FROM python:3.11-slim

RUN pip install uv

WORKDIR /

COPY main.py main.py
COPY uv.lock uv.lock
COPY pyproject.toml pyproject.toml
COPY README.md README.md
COPY test_main.py test_main.py
COPY 2303.15133.pdf 2303.15133.pdf
COPY studyboard.pdf studyboard.pdf

RUN uv sync --locked --no-cache --no-install-project

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]