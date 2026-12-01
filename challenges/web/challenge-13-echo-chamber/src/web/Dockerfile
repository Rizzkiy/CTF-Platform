FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -m ctf && chown -R ctf:ctf /app && chmod 640 /app/flag.txt /app/admin_token.txt
USER ctf
EXPOSE 5000
CMD ["python","app.py"]
