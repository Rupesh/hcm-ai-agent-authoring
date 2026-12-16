"""Read-only workspace health check, with no runtime dependencies."""
from bootstrap import main
import sys

if __name__ == '__main__':
    if len(sys.argv) != 1:
        raise SystemExit('Health check accepts no arguments')
    raise SystemExit(main())
