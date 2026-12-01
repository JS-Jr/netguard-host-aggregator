<!--
  Personal Hosts File
  Keep this document hand-maintained: generated statistics live in output/stats.json.
  The workflow deliberately does not rewrite this file on scheduled builds.
-->

<div align="center">

# 🛡️ My Personal Hosts File

**My own combined hosts file, assembled from several public blocklists with additional domains I have personally added and maintained.**

<p>
  <a href="https://github.com/JS-Jr/netguard-host-aggregator/actions/workflows/update.yml"><img src="https://img.shields.io/github/actions/workflow/status/JS-Jr/netguard-host-aggregator/update.yml?branch=main&label=build" alt="Build status"></a>
  <a href="https://github.com/JS-Jr/netguard-host-aggregator/commits/main"><img src="https://img.shields.io/github/last-commit/JS-Jr/netguard-host-aggregator?label=last%20update" alt="Last update"></a>
  <a href="https://github.com/JS-Jr/netguard-host-aggregator"><img src="https://img.shields.io/github/stars/JS-Jr/netguard-host-aggregator?style=flat" alt="GitHub stars"></a>
  <img src="https://img.shields.io/badge/format-hosts%20file-blue" alt="Hosts file format">
  <img src="https://img.shields.io/badge/automation-GitHub%20Actions-2088FF" alt="Automated with GitHub Actions">
</p>

### Quick links

[**Download hosts.txt**](https://raw.githubusercontent.com/JS-Jr/netguard-host-aggregator/main/output/netguard/hosts.txt) ·
[View source list](config/sources.yaml) ·
[Latest build statistics](output/stats.json) ·
[Build history](https://github.com/JS-Jr/netguard-host-aggregator/actions)

</div>

---

## 📊 At a glance

This is my personal hosts file. It combines entries from multiple publicly maintained blocklists, removes duplicates, and includes my own custom additions. It is an independent list for people who want to try it. It is not the same as, or the default list bundled with, the [M66B/NetGuard](https://github.com/M66B/NetGuard) Android app.

| Metric | My hosts file | StevenBlack (base) |
|---|---:|---:|
| **Unique domains** | **571,698** | 80,616 |
| **File size** | **19,665,461 bytes (18.75 MiB)** | 2,460,385 bytes (2.35 MiB) |
| **Relative size** | ~7.09× the domains | Baseline |
| **Format** | `0.0.0.0 domain` | Hosts format |

<sub>Snapshot: NetGuard build generated December 1, 2026 (UTC). StevenBlack base-list snapshot: November 30, 2026 (UTC). Counts and file sizes change as upstream sources are updated. StevenBlack comparison uses its standard unified hosts file, not its optional alternate variants.</sub>

### What contributes to the list?

| Source | Domains found | New unique domains added |
|---|---:|---:|
| AdGuard DNS filter | 198,024 | 198,024 |
| AdGuard disguised trackers | 293,911 | 188,173 |
| CERT Polska | 127,813 | 127,813 |
| StevenBlack | 80,618 | 57,668 |
| Shopee & Lazada tracking additions | 22 | 20 |
| **Final deduplicated total** | — | **571,698** |

The per-source figures above are from the latest generated statistics. A source's count can overlap with other sources, so the final total is lower than the sum of all source counts.

[See the machine-readable statistics](output/stats.json).

## ⬇️ Download

<div align="center">

### [Download my hosts.txt](https://raw.githubusercontent.com/JS-Jr/netguard-host-aggregator/main/output/netguard/hosts.txt)

<sub>Direct raw file · Updated when the generated host entries change</sub>

</div>

**Direct URL**

```text
https://raw.githubusercontent.com/JS-Jr/netguard-host-aggregator/main/output/netguard/hosts.txt
```

Use the raw URL above when adding the list to a DNS blocker or hosts-file application. Do not use the GitHub page URL ending in `/blob/main/` as a subscription URL.

## 📱 How to use it

### AdGuard Home

1. Open **Filters → DNS blocklists**.
2. Choose **Add blocklist → Add a custom list**.
3. Give it a name such as `My Custom Hosts`.
4. Paste the direct URL above and save.
5. Trigger an update of the blocklists.

### Pi-hole

1. Open **Adlists** in the Pi-hole administration page.
2. Add the direct URL above.
3. Update Gravity to download and apply the list.

### Android / other hosts-file apps

If your app supports remote hosts sources, add the direct URL as a custom source and refresh it. App menus differ, so follow the instructions for your particular app.

### Windows, Linux, and macOS

The file uses standard hosts-file mappings. Advanced users can download it and merge the entries into their system hosts file. Back up the existing file first and be aware that a very large hosts file may be unsuitable for some devices or applications.

## 🧩 What is included?

- **Advertising and DNS filtering** from AdGuard.
- **Disguised CNAME trackers** from AdGuard's tracker data.
- **Phishing and malicious-domain coverage** from CERT Polska.
- **Unified adware and malware domains** from StevenBlack's base hosts list.
- **Additional Shopee and Lazada tracking hostnames**, maintained in this repository.

The project aggregates upstream lists; it does not claim that every entry is malicious or that every possible ad, tracker, or phishing domain is covered.

## 🔄 Updates and build behavior

GitHub Actions runs the aggregation automatically on a schedule and can also be started manually.

- **Automatic scheduled/push builds:** the generated host entries are compared with the currently committed list. A commit is made only when the actual entries change.
- **Manual build:** use **Actions → Update NetGuard Hosts → Run workflow**. Manual runs bypass the host-entry comparison so generated output can be deliberately refreshed/committed.
- **Validation:** the workflow runs parser tests and validates the generated list before publishing.
- **README maintenance:** this README is intentionally not rewritten by scheduled builds. That keeps routine updates from generating README-only commit noise.

The current build status is shown by the badge at the top. Detailed source counts and generation time are in [output/stats.json](output/stats.json).

## ⚠️ Important notes

- **Large list:** at the snapshot above, NetGuard contains over 570,000 domains and the file is about 18.75 MiB. Some devices, apps, routers, or DNS services may have size or performance limits.
- **False positives are possible:** blocking a domain can affect a website or app feature if it shares infrastructure with a blocked tracker or service. If something stops working, temporarily disable the list or add the affected domain to your blocker's allowlist.
- **Not a replacement for security software:** a hosts list is one layer of protection, not a guarantee against malware, phishing, or all forms of tracking.
- **Review before deployment:** users should choose a blocklist appropriate for their device and tolerance for breakage.

## 🧱 Project structure

```text
.
├── config/
│   ├── custom/             # Repository-maintained custom domains
│   └── sources.yaml        # Enabled upstream sources and formats
├── engine/
│   ├── aggregator.py       # Download, parse, validate, and generate
│   └── test_parser.py      # Parser tests
├── output/
│   ├── netguard/
│   │   └── hosts.txt       # Published combined hosts file
│   ├── sources.txt         # Sources used for the latest build
│   └── stats.json          # Machine-readable build statistics
├── requirements.txt
└── .github/
    └── workflows/
        └── update.yml      # Automated build workflow
```

## 🔎 Sources and acknowledgements

This project aggregates and builds upon work maintained by:

- [AdGuard DNS filter](https://adguardteam.github.io/AdGuardSDNSFilter/Filters/filter.txt)
- [AdGuard CNAME tracker data](https://github.com/AdguardTeam/cname-trackers)
- [CERT Polska](https://hole.cert.pl/)
- [StevenBlack/hosts](https://github.com/StevenBlack/hosts)

Please visit and support the upstream projects. This is an independent personal hosts-file project and is not affiliated with or endorsed by these maintainers.

## 📄 License and contributions

The aggregation code and repository-maintained configuration are provided under the repository's applicable license. Each upstream list remains subject to its own license and usage terms; check the linked source project before redistributing its contents.

Found a broken source, false positive, or improvement? Please open an [issue](https://github.com/JS-Jr/netguard-host-aggregator/issues) with the affected domain, source, and enough detail to reproduce the problem.

---

<div align="center">

**My personal combination of community-maintained hosts lists and custom additions.**

<sub>Generated list: <a href="output/netguard/hosts.txt">hosts.txt</a> · Statistics: <a href="output/stats.json">stats.json</a></sub>

</div>
