# App V2 image. Build from the REPOSITORY ROOT:
#   docker build -f app_v2/Dockerfile -t oral-disease-v2 .
# Serves on port 7860 (Hugging Face Spaces / Railway / Render / Fly friendly).
FROM python:3.11-slim
WORKDIR /app
COPY app_v2/requirements.txt /app/app_v2/requirements.txt
RUN pip install --no-cache-dir -r /app/app_v2/requirements.txt
COPY app_v2 /app/app_v2
COPY artifacts /app/artifacts
# To enable live screening inside the image, also copy a trained model in:
#   COPY models /app/models
# and install TensorFlow (CPU) — see app_v2/README.md.
EXPOSE 7860
CMD ["uvicorn", "app_v2.backend.main:app", "--host", "0.0.0.0", "--port", "7860"]
