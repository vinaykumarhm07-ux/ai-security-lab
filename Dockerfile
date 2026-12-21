# Runs the System Under Test (SUT) as a container on port 8000.
FROM python:3.13-slim

WORKDIR /app

# Install only what the SUT needs (not Playwright, not the test tools).
RUN pip install --no-cache-dir "fastapi==0.168.1" "pydantic==2.14.4" "uvicorn==0.58.0" "python-multipart==0.0.34"

COPY sut_app ./sut_app

EXPOSE 8000

# Bind to all interfaces so the port is reachable from outside the container.
CMD ["python", "-m", "uvicorn", "sut_app.main:app", "--host", "0.0.0.0", "--port", "8000"]
