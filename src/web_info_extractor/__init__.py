
"""Web information extraction package."""

import argparse

from web_info_extractor.extractor import WebExtractor, parse_html

__all__ = ["WebExtractor", "main", "parse_html"]


def main() -> None:
    """Run the web information extractor from the command line."""
    parser = argparse.ArgumentParser(
        description="Extract a webpage title and unique links."
    )
    parser.add_argument(
        "url",
        help="URL of the webpage to extract",
    )
    args = parser.parse_args()

    extractor = WebExtractor()
    result = extractor.extract(args.url)

    print(f"Title: {result['title']}")
    print(f"Links: {result['unique_count']}")

    for link in result["links"]:
        print(f"- {link}")
