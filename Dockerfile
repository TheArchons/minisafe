FROM ghcr.io/astral-sh/uv:alpine

COPY . .

CMD ["uv", "run", "uvicorn", "src.main:app", "--host", "0.0.0.0"]
