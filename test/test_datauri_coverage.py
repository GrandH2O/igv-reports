import unittest
from gzip import compress
from igv_reports.datauri import get_data_uri


class DataUriTest(unittest.TestCase):

    def test_string_input(self):
        data = "Hello, World!"
        result = get_data_uri(data)
        self.assertTrue(result.startswith("data:application/gzip;base64,"))

    def test_gzipped_bytes_input(self):
        data = compress(b"Hello, World!")
        result = get_data_uri(data)
        self.assertTrue(result.startswith("data:application/gzip;base64,"))

    def test_non_gzipped_bytes_input(self):
        data = b'\x00\x01\x02\x03'
        result = get_data_uri(data)
        self.assertTrue(result.startswith("data:application:octet-stream;base64,"))

    def test_empty_string(self):
        result = get_data_uri("")
        self.assertTrue(result.startswith("data:application/gzip;base64,"))

    def test_result_is_string(self):
        result = get_data_uri("test data")
        self.assertIsInstance(result, str)


if __name__ == '__main__':
    unittest.main()
