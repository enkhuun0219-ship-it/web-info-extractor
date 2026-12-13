import runpy
import sys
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
            <a href="https://example.com/about">Duplicate</a>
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

    def test_parse_html_skips_invalid_and_empty_hrefs(self) -> None:
        mock_soup = Mock()
        mock_soup.find.return_value = None

        anchor_without_href = Mock()
        anchor_without_href.get.return_value = None

        anchor_with_empty_href = Mock()
        anchor_with_empty_href.get.return_value = "   "

        valid_anchor = Mock()
        valid_anchor.get.return_value = "/valid"

        mock_soup.find_all.return_value = [
            anchor_without_href,
            anchor_with_empty_href,
            valid_anchor,
        ]

        with patch(
            "web_info_extractor.extractor.BeautifulSoup",
            return_value=mock_soup,
        ):
            result = parse_html(
                "<html></html>",
                "https://example.com",
            )

        self.assertEqual(
            result,
            {
                "title": "",
                "links": ["https://example.com/valid"],
                "unique_count": 1,
            },
        )

    @patch("web_info_extractor.extractor.requests.get")
    def test_extract_uses_timeout_and_redirect_url(self, mock_get: Mock) -> None:
        response = Mock()
        response.url = "https://example.com/final/"
        response.text = '<title>Final</title><a href="../next">Next</a>'
        mock_get.return_value = response

        result = WebExtractor(timeout=3.5).extract("https://example.com/start")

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
    def test_extract_handles_request_errors(self, mock_get: Mock) -> None:
        mock_get.side_effect = requests.Timeout("timed out")

        result = WebExtractor().extract("https://example.com")

        self.assertEqual(
            result,
            {"title": "", "links": [], "unique_count": 0},
        )

    @patch("web_info_extractor.extractor.requests.get")
    def test_extract_handles_http_errors(self, mock_get: Mock) -> None:
        response = Mock()
        response.raise_for_status.side_effect = requests.HTTPError("404")
        mock_get.return_value = response

        result = WebExtractor().extract("https://example.com/missing")

        self.assertEqual(
            result,
            {"title": "", "links": [], "unique_count": 0},
        )

    def test_main(self) -> None:
        output = StringIO()

        mock_extractor = Mock()
        mock_extractor.extract.return_value = {
            "title": "Example Domain",
            "links": ["https://example.com/about"],
            "unique_count": 1,
        }

        with (
            patch.object(
                sys,
                "argv",
                ["web-info-extractor", "https://example.com"],
            ),
            patch(
                "web_info_extractor.WebExtractor",
                return_value=mock_extractor,
            ),
            redirect_stdout(output),
        ):
            main()

        self.assertEqual(
            output.getvalue(),
            "Title: Example Domain\nLinks: 1\n- https://example.com/about\n",
        )

    def test_package_main_entry_point(self) -> None:
        output = StringIO()

        mock_extractor = Mock()
        mock_extractor.extract.return_value = {
            "title": "Example Domain",
            "links": [],
            "unique_count": 0,
        }

        with (
            patch.object(
                sys,
                "argv",
                ["web-info-extractor", "https://example.com"],
            ),
            patch(
                "web_info_extractor.WebExtractor",
                return_value=mock_extractor,
            ),
            redirect_stdout(output),
        ):
            runpy.run_module(
                "web_info_extractor",
                run_name="__main__",
            )

        self.assertIn("Title: Example Domain", output.getvalue())
        self.assertIn("Links: 0", output.getvalue())

    def test_package_main_module_import_does_not_run_main(self) -> None:
        with patch("web_info_extractor.main") as mock_main:
            runpy.run_module(
                "web_info_extractor.__main__",
                run_name="web_info_extractor.__main__",
            )

        mock_main.assert_not_called()


if __name__ == "__main__":
    unittest.main()
