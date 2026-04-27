# Workspace

## Overview

Flask web app — "Integrated Advisory Engine" for analyzing transactions against
Indian Companies Act, Income Tax, and GST rules. Single-file app at `main.py`.

## Stack

- **Language**: Python 3.12
- **Framework**: Flask 3
- **Production server**: gunicorn 25
- **Entry point**: `main.py` (`app` = Flask instance)

## Run / Deploy

- **Dev (auto-reload)**: workflow `artifacts/api-server: Audit Analyzer` runs
  `gunicorn --chdir /home/runner/workspace --bind 0.0.0.0:8080 --workers 1 --reload main:app`
- **Production**: same gunicorn command (2 workers), configured in
  `artifacts/api-server/.replit-artifact/artifact.toml` under `[services.production.run]`
- **Restart locally**: use the workflows tool to restart `artifacts/api-server: Audit Analyzer`
- **Publish**: click the Publish button in the workspace; deployment is autoscale.

## Dependencies

`requirements.txt` lists `flask` and `gunicorn`.
