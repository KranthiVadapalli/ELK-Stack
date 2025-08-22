# Use a lightweight Python base image
FROM python:3.9-slim

# Create a working directory in the container
WORKDIR /app

# Copy requirements file (if you have one)
COPY requirements.txt /app/

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . /app/

# Expose the port that your Flask app listens on (default 5000)
EXPOSE 5000

# Set environment variables for Flask
ENV FLASK_APP=app.py
ENV FLASK_RUN_HOST=0.0.0.0

# Run the Flask app
CMD ["flask", "run"]
