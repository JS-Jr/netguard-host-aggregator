from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import ipaddress
import json
import re
import sys

import requests
import yaml


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT / "config" / "sources.yaml"
OUTPUT_DIR = ROOT / "output" / "netguard"

HOSTS_FILE = OUTPUT_DIR / "hosts.txt"
STATS_FILE = ROOT / "output" / "stats.json"
SOURCES_FILE = ROOT / "output" / "sources.txt"

USER_AGENT = "NetGuard-Host-Aggregator/1.0"
TIMEOUT = (15, 90)
MIN_DOMAINS = 1000  # Refuse to publish suspiciously small blocklists.

DOMAIN_PATTERN = re.compile(
    r"^(?=.{1,253}$)"
    r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
    r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$"
)

ADGUARD_PATTERN = re.compile(
    r"^\|\|([a-z0-9.-]+)\^"
)


# --------------------------------------------------
# DOMAIN NORMALIZATION
# --------------------------------------------------

def normalize_domain(value):
    domain = value.strip().lower().rstrip(".")

    if not domain or len(domain) > 253:
        return None

    try:
        domain = domain.encode("idna").decode("ascii")
    except UnicodeError:
        return None

    try:
        ipaddress.ip_address(domain)
        return None
    except ValueError:
        pass

    if not DOMAIN_PATTERN.fullmatch(domain):
        return None

    return domain


# --------------------------------------------------
# PARSE HOSTS FILE
# --------------------------------------------------

def parse_hosts_line(line):
    parts = line.split()

    if len(parts) < 2:
        return set()

    try:
        ipaddress.ip_address(parts[0])
    except ValueError:
        return set()

    domains = set()

    for item in parts[1:]:
        domain = normalize_domain(item)

        if domain:
            domains.add(domain)

    return domains


# --------------------------------------------------
# PARSE DOMAIN LIST
# --------------------------------------------------

def parse_domains_line(line):
    line = line.split("#", 1)[0].strip()

    if not line or line.startswith(("!", "[")):
        return set()

    domain = normalize_domain(line)

    return {domain} if domain else set()


# --------------------------------------------------
# PARSE ADGUARD FILTER
# --------------------------------------------------

def parse_adguard_line(line):
    line = line.strip()

    if not line or line.startswith(("!", "#", "@@", "[")):
        return set()

    match = ADGUARD_PATTERN.match(line)

    if not match:
        return set()

    domain = normalize_domain(match.group(1))

    return {domain} if domain else set()


# --------------------------------------------------
# DOWNLOAD SOURCE
# --------------------------------------------------

def download_source(session, source):
    name = source["name"]
    url = source["url"]

    print(f"Downloading: {name}")

    response = session.get(
        url,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    content = response.text

    if not content.strip():
        raise ValueError(f"Source returned an empty file: {name}")

    print(f"Downloaded: {name} ({len(content)} characters)")

    return content


# --------------------------------------------------
# PARSE SOURCE
# --------------------------------------------------

def parse_source(content, source):
    source_format = source["format"]
    domains = set()

    for line in content.splitlines():

        if source_format == "hosts":
            domains.update(parse_hosts_line(line))

        elif source_format == "domains":
            domains.update(parse_domains_line(line))

        elif source_format == "adguard":
            domains.update(parse_adguard_line(line))

        else:
            raise ValueError(
                f"Unsupported format: {source_format}"
            )

    return domains


# --------------------------------------------------
# LOAD CONFIGURATION
# --------------------------------------------------

def load_sources():
    if not CONFIG_FILE.exists():
        raise FileNotFoundError(
            f"Configuration not found: {CONFIG_FILE}"
        )

    with CONFIG_FILE.open(encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Invalid YAML configuration")

    sources = config.get("sources")

    if not isinstance(sources, list):
        raise ValueError("Configuration must contain a sources list")

    enabled_sources = [
        source for source in sources
        if isinstance(source, dict) and source.get("enabled") is True
    ]

    if not enabled_sources:
        raise ValueError("No enabled sources found")

    for source in enabled_sources:
        for field in ("name", "url", "format"):
            if not source.get(field):
                raise ValueError(
                    f"Source is missing required field: {field}"
                )

    return enabled_sources


# --------------------------------------------------
# WRITE OUTPUT FILES
# --------------------------------------------------

def write_outputs(all_domains, source_counts, source_names):

    # Validate before touching existing output files. This prevents a broken
    # source/configuration from replacing a previously good blocklist.
    total_domains = len(all_domains)
    if total_domains < MIN_DOMAINS:
        raise ValueError(
            f"Refusing to publish only {total_domains} domains; "
            f"minimum expected is {MIN_DOMAINS}"
        )

    invalid_domains = [
        domain for domain in all_domains
        if normalize_domain(domain) != domain
    ]
    if invalid_domains:
        raise ValueError(
            f"Refusing to publish {len(invalid_domains)} invalid domain entries"
        )

    generated_at = datetime.now(timezone.utc).isoformat()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    STATS_FILE.parent.mkdir(parents=True, exist_ok=True)

    hosts_content = (
        "# NetGuard Host Aggregator\n"
        f"# Generated at: {generated_at}\n"
        "# Generated automatically by GitHub Actions\n"
        "# Format: 0.0.0.0 domain\n\n"
    )

    hosts_content += "".join(
        f"0.0.0.0 {domain}\n"
        for domain in sorted(all_domains)
    )

    # Verify the rendered file before publishing it.
    entry_count = sum(
        1 for line in hosts_content.splitlines()
        if line.startswith("0.0.0.0 ")
    )
    if entry_count != total_domains:
        raise ValueError(
            f"Output validation failed: expected {total_domains} entries, "
            f"found {entry_count}"
        )

    HOSTS_FILE.write_text(
        hosts_content,
        encoding="utf-8"
    )

    stats = {
        "generated_at": generated_at,
        "total_domains": total_domains,
        "sources": source_counts
    }

    STATS_FILE.write_text(
        json.dumps(stats, indent=2),
        encoding="utf-8"
    )

    SOURCES_FILE.write_text(
        "\n".join(source_names) + "\n",
        encoding="utf-8"
    )

    print("\nOutput generated successfully!")
    print(f"Total unique domains: {total_domains}")
    print(f"Validated hosts entries: {entry_count}")
    print(f"Hosts file: {HOSTS_FILE}")


# --------------------------------------------------
# MAIN AGGREGATION PROCESS
# --------------------------------------------------

def main():

    print("===================================")
    print(" NETGUARD HOST AGGREGATOR")
    print("===================================\n")

    sources = load_sources()

    session = requests.Session()
    session.headers.update({
        "User-Agent": USER_AGENT
    })

    all_domains = set()
    source_counts = {}
    source_names = []

    try:
        for source in sources:

            content = download_source(session, source)

            domains = parse_source(content, source)

            if not domains:
                raise ValueError(
                    f"No valid domains extracted from {source['name']}"
                )

            new_domains = domains - all_domains
            all_domains.update(domains)

            source_counts[source["name"]] = {
                "domains_found": len(domains),
                "new_unique_domains": len(new_domains)
            }

            source_names.append(
                f"{source['name']} - {source['url']}"
            )

            print(
                f"Processed: {source['name']} "
                f"({len(domains)} domains)\n"
            )

        write_outputs(
            all_domains,
            source_counts,
            source_names
        )

    finally:
        session.close()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"\nERROR: {error}", file=sys.stderr)
        sys.exit(1)
