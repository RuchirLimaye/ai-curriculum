"""Command-line interface. Exit codes: 0 all healthy, 1 some failed, 2 configuration/usage error."""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
import tomllib

import httpx
from pydantic import ValidationError

from . import __version__
from .checker import run_checks
from .models import CheckResult, Settings
from .report import load_settings, render_json, render_table


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="healthwatch", description="Concurrent HTTP health checker")
    p.add_argument("config", help="path to a TOML file with [[targets]]")
    p.add_argument("--concurrency", type=int, help="override max parallel checks")
    p.add_argument("--retries", type=int, help="override retry count")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("-v", "--verbose", action="store_true", help="debug logging to stderr")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


async def _run(settings: Settings, transport: httpx.AsyncBaseTransport | None) -> list[CheckResult]:
    async with httpx.AsyncClient(
        transport=transport, follow_redirects=True, headers={"User-Agent": f"healthwatch/{__version__}"}
    ) as client:
        return await run_checks(settings, client)


def main(argv: list[str] | None = None, *, transport: httpx.AsyncBaseTransport | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.WARNING,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )
    try:
        settings = load_settings(args.config)
        overrides = {k: v for k, v in (("concurrency", args.concurrency), ("retries", args.retries)) if v is not None}
        if overrides:
            settings = Settings.model_validate({**settings.model_dump(mode="json"), **overrides})
    except OSError as exc:
        print(f"error: cannot read config: {exc}", file=sys.stderr)
        return 2
    except tomllib.TOMLDecodeError as exc:
        print(f"error: invalid TOML: {exc}", file=sys.stderr)
        return 2
    except ValidationError as exc:
        print(f"error: invalid configuration:\n{exc}", file=sys.stderr)
        return 2

    results = asyncio.run(_run(settings, transport))
    print(render_json(results) if args.json else render_table(results))
    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
