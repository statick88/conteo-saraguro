FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py catalog_page.py test_app.py pilot-registration.html pilot-panel.html ./
COPY catalogs/ ./catalogs/
COPY fixtures ./fixtures
COPY design/saraguro-actas/01-captura.html ./design/saraguro-actas/01-captura.html
USER 65534:65534
CMD ["python", "-B", "app.py", "--host", "0.0.0.0"]
