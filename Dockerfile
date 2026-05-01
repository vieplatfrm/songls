FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir yt-dlp

WORKDIR /app
COPY download.py .

VOLUME ["/downloads"]

ENTRYPOINT ["python", "download.py", "--output", "/downloads"]
