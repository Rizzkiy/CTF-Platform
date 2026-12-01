FROM python:3.11-slim
WORKDIR /app
COPY bot.py .
COPY admin_token.txt /app/admin_token.txt
RUN useradd -m ctf && chown -R ctf:ctf /app
USER ctf
CMD ["python","bot.py"]
