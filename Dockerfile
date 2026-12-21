# Nexvora Systems: una sola imagen con la API (FastAPI) y el sitio (Vite + pre-renderizado).
# Node y Chromium se quedan en la imagen final porque el botón "Reconstruir sitio" del panel vuelve a generar el build.

# --- 1) Dependencias de Node (node_modules completos: vite y playwright se usan al reconstruir) ---
FROM node:22-bookworm-slim AS front-deps
WORKDIR /app/frontend
ENV PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund

# --- 2) Dependencias de Python en un venv ---
FROM python:3.12-slim-bookworm AS py-deps
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN python -m venv /opt/venv
COPY backend/requirements.txt /tmp/requirements.txt
RUN /opt/venv/bin/pip install -r /tmp/requirements.txt

# --- 3) Imagen final ---
FROM python:3.12-slim-bookworm
RUN apt-get update \
 && apt-get install -y --no-install-recommends chromium fonts-liberation \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --uid 1000 --create-home --shell /usr/sbin/nologin nexvora

# Node 22 (misma base que front-deps) copiado del stage oficial, junto con npm.
COPY --from=front-deps /usr/local/bin/node /usr/local/bin/node
COPY --from=front-deps /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx

COPY --from=py-deps /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    ENV=production \
    BUILD_ON_START=true \
    BUILD_BACKEND_URL=http://127.0.0.1:8000 \
    PRERENDER_CHROME=/usr/bin/chromium \
    PRERENDER_NO_SANDBOX=1

WORKDIR /app
COPY --chown=nexvora:nexvora backend/ backend/
COPY --chown=nexvora:nexvora legacy/img/ legacy/img/
COPY --chown=nexvora:nexvora frontend/ frontend/
COPY --chown=nexvora:nexvora --from=front-deps /app/frontend/node_modules frontend/node_modules
COPY --chown=nexvora:nexvora docker/entrypoint.sh /app/docker/entrypoint.sh
RUN mkdir -p backend/data backend/uploads && chown nexvora:nexvora /app /app/backend/data /app/backend/uploads

WORKDIR /app/backend
USER nexvora
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
  CMD python -c "import sys,urllib.request; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4).status == 200 else 1)"
ENTRYPOINT ["/app/docker/entrypoint.sh"]
