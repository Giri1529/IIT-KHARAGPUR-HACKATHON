FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV ANTHROPIC_API_KEY=""
ENV OPENAI_API_KEY=""

CMD ["python", "main.py", "--data_dir", "dataset/test", "--output_file", "results.csv"]
