# Use an official Python image as the base image
FROM python:3.12

# Set the working directory inside the container
WORKDIR /app

# Install system dependencies required for building Python packages
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    python3-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy the project files into the container
COPY . /app

# Install Python dependencies
# RUN pip install --upgrade pip
RUN pip install --no-cache-dir --no-deps -r requirements.txt

# Expose a port (if needed for a web app; otherwise, this can be omitted)
# EXPOSE 5000

# Set the default command to run the script
CMD ["python", "main.py"]