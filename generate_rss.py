import os
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.dom import minidom

API_KEY = os.environ.get("OTX_API_KEY")

if not API_KEY:
    raise Exception("OTX_API_KEY not found")

headers = {
    "X-OTX-API-KEY": API_KEY
}

# Retrieve all pulses using pagination
all_pulses = []
url = "https://otx.alienvault.com/api/v1/pulses/my"

while url:

    response = requests.get(
        url,
        headers=headers
    )

    response.raise_for_status()

    data = response.json()

    all_pulses.extend(data.get("results", []))

    url = data.get("next")

print(f"Retrieved {len(all_pulses)} pulses")

# Sort newest modified first
all_pulses.sort(
    key=lambda x: x.get("modified", ""),
    reverse=True
)

# Build RSS structure
rss = ET.Element("rss")
rss.set("version", "2.0")

channel = ET.SubElement(rss, "channel")

ET.SubElement(
    channel,
    "title"
).text = "TechniGRL OTX Threat Intelligence Feed"

ET.SubElement(
    channel,
    "link"
).text = "https://otx.alienvault.com"

ET.SubElement(
    channel,
    "description"
).text = "Recent OTX Pulses published by TechniGRL"

for pulse in all_pulses:

    item = ET.SubElement(channel, "item")

    pulse_id = pulse.get("id", "")
    pulse_name = pulse.get("name", "Untitled Pulse")
    pulse_description = pulse.get("description") or "No description provided."
    pulse_link = f"https://otx.alienvault.com/pulse/{pulse_id}"

    ET.SubElement(item, "title").text = pulse_name
    ET.SubElement(item, "link").text = pulse_link
    ET.SubElement(item, "guid").text = pulse_id

    description = (
        f"{pulse_description}\n\n"
        f"IOC Count: {pulse.get('indicator_count', 0)}\n"
        f"TLP: {pulse.get('TLP', 'Unknown')}\n"
        f"Adversary: {pulse.get("adversary") or "Unknown"}\n\n"
        f"View Pulse:\n{pulse_link}"
    )

    ET.SubElement(
        item,
        "description"
    ).text = description

    modified = pulse.get("modified")

    if modified:

        try:

            dt = datetime.fromisoformat(
                modified.replace("Z", "+00:00")
            )

            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)

            pub_date = format_datetime(
                dt,
                usegmt=True
            )

        except Exception:
            pub_date = modified

        ET.SubElement(
            item,
            "pubDate"
        ).text = pub_date

# Pretty-print XML
rough_xml = ET.tostring(
    rss,
    encoding="utf-8"
)

pretty_xml = minidom.parseString(
    rough_xml
).toprettyxml(indent="    ")

with open(
    "feed.xml",
    "w",
    encoding="utf-8"
) as f:
    f.write(pretty_xml)

print("RSS feed generated successfully.")
print("feed.xml written")
print(f"Total Pulses Included: {len(all_pulses)}")
