FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 GREENLEAF_DB=/data/greenleaf.db
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p /data
EXPOSE 8000
# Seed sample data on first start, then serve with gunicorn
CMD ["sh", "-c", "[ -f \"$GREENLEAF_DB\" ] || python seed_data.py; gunicorn -w 2 -b 0.0.0.0:8000 'app:create_app()'"]
