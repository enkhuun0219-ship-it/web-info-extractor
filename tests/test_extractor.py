
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import Mock, patch

import requests

from web_info_extractor import main
from web_info_extractor.extractor import WebExtractor, parse_html


class ExtractorTests(unittest.TestCase):

    def test_parse_html_resolves_and_deduplicates_links(self) -> None:
        html = """
        <html>
          <head><title> Example Page </title></head>
          <body>
            <a href="/about">About</a>
            <a href="https://example.com/about">About duplicate</a>
            <a href="https://example.com/contact">Contact</a>
            <a href="mailto:test@example.com">Email</a>
          </body>
        </html>
        """

        result = parse_html(html, "https://example.com/base")

        self.assertEqual(
            result,
            {
                "title": "Example Page",
                "links": [
                    "https://example.com/about",
                    "https://example.com/contact",
                ],
                "unique_count": 2,
            },
        )

    def test_parse_html_without_title(self) -> None:
        result = parse_html(
            "<a href='/page'>Page</a>",
            "https://example.com",
        )

        self.assertEqual(result["title"], "")

    @patch("web_info_extractor.extractor.requests.get")
    def test_extract_uses_timeout_and_redirect_url(
        self, mock_get: Mock
    ) -> None:
        response = Mock()
        response.url = "https://example.com/final/"
        response.text = (
            '<title>Final</title>'
            '<a href="../next">Next</a>'
        )
        mock_get.return_value = response

        result = WebExtractor(timeout=3.5).extract(
            "https://example.com/start"
        )

        mock_get.assert_called_once_with(
            "https://example.com/start",
            timeout=3.5,
        )
        self.assertEqual(result["title"], "Final")
        self.assertEqual(
            result["links"],
            ["https://example.com/next"],
        )

    @patch("web_info_extractor.extractor.requests.get")
    def test_extract_handles_request_errors(
        self, mock_get: Mock
    ) -> None:
        mock_get.side_effect = requests.Timeout("timed out")

        result = WebExtractor().extract("https://example.com")

        self.assertEqual(
            result,
            {"title": "", "links": [], "unique_count": 0},
        )

    @patch("web_info_extractor.extractor.requests.get")
    def test_extract_handles_http_errors(
        self, mock_get: Mock
    ) -> None:
        response = Mock()
        response.raise_for_status.side_effect = requests.HTTPError("404")
        mock_get.return_value = response

        result = WebExtractor().extract(
            "https://example.com/missing"
        )

        self.assertEqual(
            result,
            {"title": "", "links": [], "unique_count": 0},
        )

    def test_parse_html_skips_anchor_without_href(self) -> None:
        html = '<a>Missing href</a>'

        result = parse_html(html, "https://example.com")

        self.assertEqual(result["links"], [])
        self.assertEqual(result["unique_count"], 0)

    def test_parse_html_skips_empty_href(self) -> None:
        html = '<a href="">Empty link</a>'

        result = parse_html(html, "https://example.com")

        self.assertEqual(result["links"], [])
        self.assertEqual(result["unique_count"], 0)

    def test_main(self) -> None:
        output = StringIO()

        with redirect_stdout(output):
            main()

        self.assertEqual(
            output.getvalue(),
            "Hello from web-info-extractor!\n",
        )


if __name__ == "__main__":
    unittest.main()
