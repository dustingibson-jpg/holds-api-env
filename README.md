# holds-api-env

API environment and service workspace.

## Local Setup
- Create virtual environment: `python3 -m venv .venv`
- Activate virtual environment: `source .venv/bin/activate`
- Copy environment template: `cp .env.example .env` (keep `.env` untracked)

## Git Workflow
- Keep `main` clean and runnable.
- Create feature branches off `main` (`git switch -c feat/<name>`).
- Commit focused changes and open a Pull Request to merge into `main`.

## App Factory & Virtual Environment
- This project uses the `create_app()` factory in `holds_api/__init__.py`, with the `/health` blueprint registered from `holds_api/main/__init__.py`.
- Activate `.venv` (`source .venv/bin/activate`) and install dependencies with `pip install -r requirements.txt` before running checks.
- Verify the app with `python -c "from holds_api import create_app; app = create_app('default'); c = app.test_client(); print(c.get('/health').status_code)"`.
