# Use the SLIM version to drastically reduce image size
FROM python:3.13.7-slim

# work dir
WORKDIR /app

# copy requirements and install dependencies
COPY requirements.txt .

# RUN and install packages
RUN pip install --no-cache-dir -r requirements.txt

# COPY rest of application
COPY . .

# expose port
EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]