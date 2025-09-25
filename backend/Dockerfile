# Use the official Playwright image which comes with all dependencies pre-installed.
# This is the most reliable way to run Playwright in Docker.
FROM mcr.microsoft.com/playwright/python:v1.43.0-jammy

# Set the working directory inside the container
WORKDIR /app

# Copy and install your Python application's packages
COPY ./requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# The browsers and system dependencies are already included in this image,
# so no 'playwright install' commands are needed.

# Copy the rest of your application code into the container
COPY . /app

# Set the Python path so imports work correctly
ENV PYTHONPATH=/app

# Expose the port your application runs on
EXPOSE 8000

# The command to run your application
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
