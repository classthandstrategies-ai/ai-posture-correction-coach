# Container image for the web app. This is the most RELIABLE way to deploy the
# posture coach, because computer-vision libraries (OpenCV) need a few system
# packages that a plain serverless host may not have.
#
# Works on Railway, Render, Fly.io, Google Cloud Run, or any Docker host.
FROM python:3.12-slim

# System libraries OpenCV needs at runtime (image/video codecs + libGL).
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgl1 \
        libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies first (better build caching).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project.
COPY . .

# The platform provides $PORT; default to 8000 for local `docker run`.
ENV PORT=8000
EXPOSE 8000

CMD ["sh", "-c", "uvicorn webapp.main:app --host 0.0.0.0 --port ${PORT}"]
