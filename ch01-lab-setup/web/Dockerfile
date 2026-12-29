FROM python:3.12-slim
WORKDIR /srv
COPY app.py .
COPY files/ files/
EXPOSE 80
CMD ["python3", "-u", "app.py"]
