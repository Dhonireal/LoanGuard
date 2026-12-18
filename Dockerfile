FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --uid 10001 --home-dir /app appuser
COPY app.py config.py data.py scorer.py ./
COPY templates/ templates/
COPY static/ static/
COPY samples/ samples/
USER 10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=15s CMD python -c "import os,urllib.request;urllib.request.urlopen('http://127.0.0.1:'+os.environ.get('PORT','8080')+'/health',timeout=2).read()"
CMD ["sh","-c","exec gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 2 --threads 2 app:app"]
