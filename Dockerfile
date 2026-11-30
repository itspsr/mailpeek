FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 DATABASE_URL=sqlite:////data/mailpeek.db
WORKDIR /srv/mailpeek
COPY pyproject.toml README.md LICENSE ./
COPY app ./app
RUN pip install --no-cache-dir '.[postgres]' && useradd -u 10001 -M mailpeek && mkdir /data && chown mailpeek /data
USER mailpeek
EXPOSE 8000
CMD ["mailpeek", "serve", "--host", "0.0.0.0"]
