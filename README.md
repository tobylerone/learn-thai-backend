# Simple FastAPI (development)

This is a minimal FastAPI project converted from Django REST.


Quick start (build and run with Docker):

```bash
docker build -t learn-thai-backend .
docker run -p 8000:8000 learn-thai-backend
```

Then open http://localhost:8000/api/hello/ and the OpenAPI docs at http://localhost:8000/docs

Locally with Poetry (optional):

```bash
poetry install
# run the FastAPI app locally
poetry run uvicorn app.main:app --reload
```
---

Full workflow: local development → CI/build → staging → production

1) Local development
- Run with Docker Compose (recommended for parity with production):

```bash
docker compose up --build
docker-compose up --build # legacy
```

- Fast iteration: the `docker-compose.yml` mounts the source into the container so code changes reload immediately. Use the `.env` file for development-only variables.
-- Dev settings: run with `uvicorn` for development. This project no longer uses Django migrations.

2) CI / Build
- Lock dependencies with Poetry: `poetry lock` and commit `poetry.lock`.
- Run tests in CI: `poetry run pytest` (or your test command).
- Build a production image in CI, tag it with a commit SHA or semantic version, and push to a container registry. Example build command used in CI:

```bash
docker build -t registry.example.com/learn-thai-backend:$CI_COMMIT_SHA -f Dockerfile .
docker push registry.example.com/learn-thai-backend:$CI_COMMIT_SHA
```

3) Staging
- Deploy the same built image to a staging environment that mirrors production (DB, caching, environment variables).
- Run smoke tests and migration dry-runs here before promoting the image to production.

4) Production deployment
- Configuration: inject secrets and environment variables via your platform or a secrets manager (do NOT keep production secrets in repository `.env`).
- Use a WSGI server such as `gunicorn` instead of Django's `runserver`.
- Migrations and static files: run `python manage.py migrate` and `python manage.py collectstatic` as part of your release process (one-off jobs or during image build depending on your strategy).
- Reverse proxy / TLS: put a load balancer or Nginx in front of the app for TLS termination and static file / buffering offload.
- Rolling/zero-downtime deploys: use orchestration (Kubernetes, ECS, or platform features) to perform rolling updates or blue-green deploys.

Docker & image best practices
- Use multi-stage builds where you compile or install build-time dependencies in a builder stage and copy only runtime artifacts into a smaller final image.
- Avoid mounting source in production; use the built image as an immutable artifact.
- Run the container as a non-root user in production for improved security.
- Pin dependency versions with `poetry.lock` for reproducible builds.

Secrets & environment handling
- Local dev: `.env` + `docker compose` is fine and convenient.
- CI/Prod: store secrets in CI secret storage or a secrets manager (GitHub Actions secrets, AWS Secrets Manager, HashiCorp Vault) and inject them at deploy-time.

Operational considerations
- Logging: write logs to stdout/stderr and collect them with a logging/aggregation service.
- Monitoring: add health checks, metrics, and alerting.
- Backups: schedule database backups and test restore procedures for critical data.

Quick command cheatsheet

```bash
# Local dev (compose)
docker compose up --build

# Local dev with poetry
poetry install
poetry run uvicorn app.main:app --reload

# Build production image (CI / locally)
docker build -t registry.example.com/learn-thai-backend:$CI_COMMIT_SHA -f Dockerfile .

# Push to registry
docker push registry.example.com/learn-thai-backend:$CI_COMMIT_SHA

# Run migrations as a one-off container
docker run --rm -e DATABASE_URL=$DATABASE_URL registry.example.com/learn-thai-backend:$TAG python manage.py migrate

# Start production server using gunicorn inside container
docker run -p 8000:8000 -e SECRET_KEY=$SECRET_KEY registry.example.com/learn-thai-backend:$TAG gunicorn backend.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

Next steps you might want me to do:
- Add a production-ready Dockerfile stage that uses `gunicorn` and runs `collectstatic`.
- Add a GitHub Actions workflow that runs tests and builds/pushes the image.
- Add example Kubernetes manifests or a `docker-compose.prod.yml` for simple deployment.

---
