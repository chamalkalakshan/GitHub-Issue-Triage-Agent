FROM python:3.12-slim

LABEL org.opencontainers.image.title="github-issue-triage-agent"
LABEL org.opencontainers.image.description="Automated triage for GitHub issues"
LABEL org.opencontainers.image.authors="Chamalka Lakshan <chamalkalakshan100@gmail.com>"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src

RUN pip install --no-cache-dir .

ENTRYPOINT ["triage-agent"]
CMD ["--help"]
