# Fast-interface container image.
# Build from the REPOSITORY ROOT (the app needs app/ and artifacts/):
#   docker build -f fast_interface/Dockerfile -t oral-disease-fast .
# Run:
#   docker run -p 7860:7860 oral-disease-fast
# Port 7860 is the Hugging Face Spaces default; any container host
# (Railway, Render, Fly.io, a VPS) can use the same image.
FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1

COPY fast_interface/requirements.txt ./fast_interface/requirements.txt
RUN pip install -r fast_interface/requirements.txt

COPY app ./app
COPY artifacts ./artifacts
COPY fast_interface ./fast_interface

EXPOSE 7860
CMD ["uvicorn", "fast_interface.main:app", "--host", "0.0.0.0", "--port", "7860"]
