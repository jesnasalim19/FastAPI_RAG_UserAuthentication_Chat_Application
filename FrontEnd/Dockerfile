FROM python:3.12-slim

WORKDIR /app

# Copy frontend dependencies
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy Streamlit application and pages
COPY . .

# Streamlit port
EXPOSE 8501

# Start the frontend
CMD ["streamlit", "run", "streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501"]