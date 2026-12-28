FROM python:3.14-slim
WORKDIR /app
RUN pip install --no-cache-dir uv

# dependencies first: this layer is rebuilt only when they change
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY . .
ENV PATH="/app/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1

# the application does not need root
RUN useradd --system app
USER app

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
