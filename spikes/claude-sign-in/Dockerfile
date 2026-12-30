FROM python:3.12-slim
RUN pip install --no-cache-dir claude-agent-sdk==0.2.205 && useradd --uid 1000 --create-home app
WORKDIR /app
COPY main.py .
USER app
ENV CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 PYTHONUNBUFFERED=1
CMD ["python", "main.py"]
