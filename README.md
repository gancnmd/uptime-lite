# uptime-lite

A tiny, zero-dependency website uptime checker written in pure Python 3.
Give it a list of URLs and it tells you which ones are up, how fast they
answer, and where they redirect to — as a clean Markdown table (or JSON).

Built during **MLH Global Hack Week: Open Source Week** as a small,
useful open-source tool: no packages to install, no API keys, nothing
between you and the standard library.

## What it does

- Reads URLs from a text file argument or from stdin, one per line
- Ignores blank lines and `#` comments in the input
- Checks each URL with `urllib` (10 second timeout, redirects followed)
- Prints a Markdown table: URL, HTTP status, latency in ms, and the
  final URL when a redirect happened
- Exits `0` when every URL is reachable (2xx/3xx), `1` otherwise —
  handy for scripts and cron jobs
- `--json` flag for machine-readable output

## Requirements

Python 3.8+ and nothing else. There is nothing to install.

## Usage

Check a file of URLs:

```bash
python3 uptime_lite.py urls.txt
```

Pipe URLs in through stdin:

```bash
printf 'https://example.com\nhttps://openrouter.ai\n' | python3 uptime_lite.py
```

JSON output:

```bash
python3 uptime_lite.py --json urls.txt
```

An input file looks like this (`#` lines are comments):

```text
# my sites
https://example.com

https://openrouter.ai
```

## Sample output

```text
| URL | Status | Latency (ms) | Final URL |
| --- | --- | ---: | --- |
| https://example.com | 200 | 511 | - |
| https://openrouter.ai | 200 | 384 | - |
| https://httpbin.org/redirect/2 | 200 | 2069 | https://httpbin.org/get |
```

A URL that cannot be reached is reported with status `ERROR` (details go
to stderr), a 4xx/5xx is shown as-is, and in both cases the exit code is
`1`.

JSON mode prints a list of objects:

```json
[
  {
    "url": "https://example.com",
    "status": 200,
    "latency_ms": 568,
    "final_url": "https://example.com",
    "error": null
  }
]
```

## Running the tests

The test suite uses only the standard library and never touches the
network:

```bash
python3 -m unittest -v
```

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 gancnmd.
