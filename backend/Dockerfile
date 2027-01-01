# Pakai Python ringan
FROM python:3.11

# Biar log langsung keluar
ENV PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /app

# Copy requirements dulu (biar caching optimal)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy semua source code
COPY . .

# Default port 8080 (Railway menyediakan env PORT saat runtime)
ENV PORT=8080

# Run FastAPI (bind ke 0.0.0.0 dan baca PORT dengan fallback 8080)
CMD ["sh", "-c", "python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}"]