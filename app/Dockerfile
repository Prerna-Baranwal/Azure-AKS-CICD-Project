FROM python:3.12-slim
WORKDIR /app
COPY server.py index.html ./
RUN useradd --create-home --uid 10001 appuser
USER appuser
EXPOSE 8080
ENV PYTHONDONTWRITEBYTECODE=1 PORT=8080
CMD ["python", "server.py"]
