FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY input.py .
COPY input_backup.py .
COPY auto_test.py .

# Create logs directory
RUN mkdir -p logs

# Set environment variable for API key (for testing)
ENV METADATA_CRAWLER_API_KEY="test-api-key-secure"

# Run the security test
CMD ["python", "auto_test.py"]
