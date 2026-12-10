#!/usr/bin/env python3
"""uptime-lite: a tiny zero-dependency website uptime checker.

Reads a list of URLs (one per line) from a file argument or stdin,
checks each one with urllib, and prints a Markdown table with the
HTTP status, latency, and final URL (if a redirect happened).

Exit code is 0 when every URL is reachable (2xx/3xx), 1 otherwise.

Usage:
    python3 uptime_lite.py urls.txt
    cat urls.txt | python3 uptime_lite.py
    python3 uptime_lite.py --json urls.txt
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 10
USER_AGENT = "uptime-lite/1.0 (+https://github.com/gancnmd)"


def parse_urls(lines):
    """Turn raw input lines into a clean list of URLs.

    Blank lines and lines starting with '#' (after stripping) are
    ignored. Surrounding whitespace is stripped from each URL.
    """
    urls = []
    for line in lines:
        cleaned = line.strip()
        if not cleaned or cleaned.startswith("#"):
            continue
        urls.append(cleaned)
    return urls


def is_reachable(status):
    """Return True when an HTTP status code counts as reachable (2xx/3xx).

    `status` may be None (network error / no response), which is not
    reachable.
    """
    if status is None:
        return False
    return 200 <= status < 400


def check_url(url, timeout=TIMEOUT_SECONDS):
    """Check one URL and return a result dict.

    Keys: url, status (int or None), latency_ms (int), final_url
    (the URL after redirects, or the original URL), error (str or None).
    """
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    start = time.monotonic()
    status = None
    final_url = url
    error = None
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = response.status
            final_url = response.geturl()
            response.read(1024)  # touch the body so the request completes
    except urllib.error.HTTPError as exc:
        # An HTTP error status (4xx/5xx) is still a response from the server.
        status = exc.code
        final_url = exc.geturl() or url
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        error = str(getattr(exc, "reason", exc))
    latency_ms = round((time.monotonic() - start) * 1000)
    return {
        "url": url,
        "status": status,
        "latency_ms": latency_ms,
        "final_url": final_url,
        "error": error,
    }


def format_markdown(results):
    """Render results as a Markdown table."""
    lines = [
        "| URL | Status | Latency (ms) | Final URL |",
        "| --- | --- | ---: | --- |",
    ]
    for r in results:
        status_text = str(r["status"]) if r["status"] is not None else "ERROR"
        final = r["final_url"] if r["final_url"] != r["url"] else "-"
        lines.append(
            "| {url} | {status} | {latency} | {final} |".format(
                url=r["url"],
                status=status_text,
                latency=r["latency_ms"],
                final=final,
            )
        )
    return "\n".join(lines)


def read_input(source):
    """Read raw lines from a file path, or stdin when source is None/'-'."""
    if source and source != "-":
        with open(source, "r", encoding="utf-8") as handle:
            return handle.readlines()
    return sys.stdin.readlines()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check the uptime of a list of URLs."
    )
    parser.add_argument(
        "file",
        nargs="?",
        default=None,
        help="Text file with one URL per line (default: read stdin).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print results as JSON instead of a Markdown table.",
    )
    args = parser.parse_args(argv)

    try:
        lines = read_input(args.file)
    except OSError as exc:
        print("uptime-lite: cannot read input: {0}".format(exc), file=sys.stderr)
        return 1

    urls = parse_urls(lines)
    if not urls:
        print("uptime-lite: no URLs given.", file=sys.stderr)
        return 1

    results = [check_url(url) for url in urls]

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print(format_markdown(results))
        for r in results:
            if r["error"]:
                print(
                    "uptime-lite: {0}: {1}".format(r["url"], r["error"]),
                    file=sys.stderr,
                )

    return 0 if all(is_reachable(r["status"]) for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
