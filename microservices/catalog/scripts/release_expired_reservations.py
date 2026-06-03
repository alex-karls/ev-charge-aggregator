#!/usr/bin/env python
"""Cron entry point: release points whose reserved_until has passed.

Run from microservices/catalog (with venv active and DATABASE_URL set):

    python scripts/release_expired_reservations.py

Schedule every 1–5 minutes (cron, systemd timer, or Windows Task Scheduler).
"""

from __future__ import annotations

import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

from app.jobs import run_release_expired_job


def main() -> int:
    try:
        count = run_release_expired_job()
    except Exception:
        logging.exception("release_expired_reservations job failed")
        return 1
    print(f"Released {count} expired reservation(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
