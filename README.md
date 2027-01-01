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
