"""Local batch entrypoint: scrape all sources and write to object storage.

Production runs the same crawl through the `/cron/crawl` route under
Vercel Cron; this module is the container/CLI entrypoint used by
`docker compose` and the backend Dockerfile's default CMD.

Exits non-zero if any source crashed, so a shell or CI caller reports a
failed execution. Per-post body fetch failures are logged but do not
fail the run.
"""

import json
import sys

from core.logging import setup_logging
from scraper.runner import run_all


def main() -> int:
    setup_logging()
    result = run_all()
    print(json.dumps(result))
    return 0 if not result["failures"] else 1


if __name__ == "__main__":
    sys.exit(main())
