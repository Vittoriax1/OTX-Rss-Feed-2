# OTX RSS Feed Generator

A Python and GitHub Actions project that converts my public AlienVault OTX pulses into an automatically updated RSS feed for use on the TechniGRL website.

## Overview

AlienVault OTX does not provide a native RSS feed for user-created pulses. This project solves that gap by retrieving my public OTX pulses through the OTX API and generating a standards-based RSS 2.0 feed.

The generated feed can be consumed by RSS readers and website integration services such as RSS Dog.

## Architecture

```text
AlienVault OTX
      ↓
OTX API
      ↓
GitHub Actions
      ↓
generate_rss.py
      ↓
feed.xml
      ↓
Raw GitHub URL
      ↓
RSS Dog
      ↓
TechniGRL Website
```

## Features

- Retrieves all pulses owned by the authenticated OTX account
- Follows API pagination so every available pulse is included
- Sorts pulses by their last-modified timestamp
- Detects new pulses when the feed is regenerated
- Reflects updates to existing pulses, including newly added IOCs
- Generates RSS 2.0 XML
- Uses RSS-compatible RFC 822 publication dates
- Pretty-prints the XML for readability
- Includes pulse metadata:
  - Pulse title
  - Description
  - OTX pulse link
  - Pulse ID
  - IOC count
  - TLP classification
  - Adversary name
  - Last-modified date
- Stores the OTX API key securely as a GitHub Actions secret
- Automatically commits the updated `feed.xml` to the repository
- Supports both scheduled and manual workflow execution

## Repository Structure

```text
OTX-Rss-Feed-2/
├── .github/
│   └── workflows/
│       └── generate-rss.yml
├── .gitignore
├── README.md
├── feed.xml
├── generate_rss.py
└── requirements.txt
```

## How It Works

The Python script requests the authenticated user's pulses from:

```text
https://otx.alienvault.com/api/v1/pulses/my
```

The API paginates its results, so the script follows the `next` URL until all pages have been retrieved.

Each pulse becomes an RSS `<item>` containing:

```xml
<item>
    <title>OTX Pulse Title</title>
    <link>OTX Pulse URL</link>
    <guid>OTX Pulse ID</guid>
    <description>
        Pulse description
        IOC count
        TLP classification
        Adversary
        Direct pulse URL
    </description>
    <pubDate>RFC 822 formatted date</pubDate>
</item>
```

The pulse's `modified` value is used for `pubDate`. When a pulse is edited or additional indicators are added, OTX updates that timestamp. The next workflow run regenerates the feed with the updated information.

## GitHub Actions Secret

The OTX API key is stored as a GitHub repository secret and is never included in the source code.

The secret must be named:

```text
OTX_API_KEY
```

Repository location:

```text
Settings
→ Secrets and variables
→ Actions
→ Repository secrets
```

The workflow makes the secret available only to the Python process:

```yaml
env:
  OTX_API_KEY: ${{ secrets.OTX_API_KEY }}
```

The Python script reads it from the environment:

```python
API_KEY = os.environ.get("OTX_API_KEY")
```

## Dependencies

The project uses the Python `requests` package.

The dependency is defined in `requirements.txt`:

```text
requests
```

GitHub Actions installs the dependency before running the generator:

```yaml
- name: Install Dependencies
  run: |
