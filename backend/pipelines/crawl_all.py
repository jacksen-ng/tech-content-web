"""Cloud Run Job entrypoint: scrape all sources and write to GCS.

Exits non-zero if any source crashed, so Cloud Run / GitHub Actions
report a failed execution. Per-post body fetch failures are logged but
do not fail the job.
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
