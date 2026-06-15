import unittest
from unittest.mock import patch, MagicMock
from igv_reports.genome import get_genome


class GenomeTest(unittest.TestCase):

    @patch('igv_reports.genome.requests.get')
    def test_get_genome_found(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"id": "hg19", "name": "Human (hg19)"},
            {"id": "hg38", "name": "Human (hg38)"},
        ]
        mock_get.return_value = mock_response

        result = get_genome("hg38")
        self.assertEqual(result, {"id": "hg38", "name": "Human (hg38)"})

    @patch('igv_reports.genome.requests.get')
    def test_get_genome_not_found(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"id": "hg19", "name": "Human (hg19)"},
            {"id": "hg38", "name": "Human (hg38)"},
        ]
        mock_get.return_value = mock_response

        with self.assertRaises(ValueError) as ctx:
            get_genome("mm10")
        self.assertIn("mm10", str(ctx.exception))
        self.assertIn("hg19", str(ctx.exception))
        self.assertIn("hg38", str(ctx.exception))

    @patch('igv_reports.genome.requests.get')
    def test_get_genome_first_match(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"id": "hg38", "name": "First"},
            {"id": "hg38", "name": "Second"},
        ]
        mock_get.return_value = mock_response

        result = get_genome("hg38")
        self.assertEqual(result["name"], "First")

    @patch('igv_reports.genome.requests.get')
    def test_get_genome_http_error(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response

        result = get_genome("hg38")
        self.assertIsNone(result)

    @patch('igv_reports.genome.requests.get')
    def test_get_genome_empty_list(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = []
        mock_get.return_value = mock_response

        with self.assertRaises(ValueError):
            get_genome("hg38")


if __name__ == '__main__':
    unittest.main()
