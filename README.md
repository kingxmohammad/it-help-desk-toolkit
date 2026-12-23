# IT Help Desk Toolkit

A small, open-source collection of read-only diagnostics for students, help desk
technicians, and anyone learning first-line technical support. Inspect operating
system information, check disk space, distinguish DNS failures from TCP
connectivity problems, and assemble a local triage report.

**Version:** 0.1.0 (initial release) · **License:** MIT

## Why this project?

Help desk teams often need consistent first-pass diagnostics before escalation.
This toolkit provides transparent, portable scripts with no third-party Python
dependencies. It is a starting point for troubleshooting, not a replacement for
enterprise monitoring, endpoint management, or organization-specific procedures.

## Quick start

Extract the archive and open a terminal in the project directory (the folder
containing this README).

### Python 3.10 or newer — Windows, Linux, macOS

Use `python` (or `py -3` on Windows, `python3` on Linux/macOS, as appropriate).
No package installation or administrative access is required.

```sh
python -m helpdesk --help
python -m helpdesk system
python -m helpdesk disk --path . --warning 85
python -m helpdesk report --output triage.report.json
python -m helpdesk connect localhost --port 443 --timeout 3
```

The localhost connectivity command may report a refusal when no local HTTPS
service is running. Replace the host and port with a service you are authorized
to troubleshoot. The command makes one DNS lookup and one logical TCP
connection attempt; address resolution may return multiple addresses.

### Windows PowerShell 5.1 (Windows)

Open PowerShell in the project folder:

```powershell
.\windows\Get-HelpDeskReport.ps1
.\windows\Get-HelpDeskReport.ps1 -OutputPath .\windows-triage.report.json
.\windows\Test-HelpDeskConnection.ps1 -ComputerName localhost -Port 443
```

Windows scripts use built-in CIM and networking commands. They may report
unavailable data where local policy or system permissions restrict access.
Follow your organization's execution policy rather than bypassing it.

## Features

| Command | What it does |
|---|---|
| `system` | OS, release, architecture and Python version |
| `disk` | Capacity, free space and configurable usage warning |
| `connect` | DNS resolution and authorized single-target TCP connectivity |
| `report` | Combined system and disk data in JSON; optional new file |
| `Get-HelpDeskReport.ps1` | Windows OS, uptime, fixed disks and adapter counts |
| `Test-HelpDeskConnection.ps1` | Windows DNS and TCP checks |

## Privacy and safety

No telemetry, no registry edits, no credentials, no remediation, no network
connections except the explicitly requested connectivity check. Reports omit
hostnames, usernames, IP addresses and hardware serial numbers by design.
A connectivity result includes the specific host you supplied. Reports can still
reveal OS versions, drive letters, capacity and network availability; review and
redact before sharing. Do not upload real support reports to public repositories.

Only troubleshoot systems you own or are authorized to support. A successful TCP
connection does not establish that the server application, TLS certificate, or
authentication is healthy. DNS resolution uses the OS resolver and can take
longer than the socket timeout.

## Tests

```sh
python -m unittest discover -s tests -v
```

The repository includes automated Python tests and a Windows PowerShell validation
workflow that will run after publishing to GitHub if Actions are enabled.

Development validation: the Python suite was run in the build environment;
PowerShell scripts require Windows testing before production use.

## Further reading

- [Troubleshooting and examples](docs/TROUBLESHOOTING.md)
- [GitHub publishing guide](docs/PUBLISHING.md)
- [Contribution guide](CONTRIBUTING.md)
- [Security and privacy](SECURITY.md)
- [Changelog](CHANGELOG.md)

This is a new project. No download, adoption, contributor or user metrics are
claimed. Improvements and legitimate community feedback are welcome.
