FROM python:3.11-slim

WORKDIR /app

# Install dependencies for both versions
COPY requirements.txt requirements_legacy.txt ./

# Install secured dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install legacy dependencies for comparison testing
RUN pip install --no-cache-dir -r requirements_legacy.txt

# Copy application files
COPY input.py input_backup.py auto_test.py ./

# Create logs directory
RUN mkdir -p logs

# Set environment variable
ENV PYTHONUNBUFFERED=1

# Run auto_test.py by default
CMD ["python", "auto_test.py"]
