import unittest

from aggregator import (
    normalize_domain,
    parse_hosts_line,
    parse_domains_line,
    parse_adguard_line,
)


class TestNetGuardParser(unittest.TestCase):

    def test_normalize_domain(self):
        self.assertEqual(
            normalize_domain("Example.COM"),
            "example.com"
        )

    def test_reject_invalid_domain(self):
        self.assertIsNone(normalize_domain("localhost"))
        self.assertIsNone(normalize_domain("invalid domain"))

    def test_parse_hosts(self):
        result = parse_hosts_line(
            "0.0.0.0 ads.example.com tracker.example.com"
        )

        self.assertEqual(
            result,
            {"ads.example.com", "tracker.example.com"}
        )

    def test_parse_hosts_ipv6(self):
        result = parse_hosts_line(
            "::1 ads.example.com"
        )

        self.assertEqual(result, {"ads.example.com"})

    def test_parse_domains(self):
        result = parse_domains_line(
            "ADS.EXAMPLE.COM"
        )

        self.assertEqual(result, {"ads.example.com"})

    def test_parse_adguard(self):
        result = parse_adguard_line(
            "||ads.example.com^"
        )

        self.assertEqual(result, {"ads.example.com"})

    def test_ignore_adguard_allow_rule(self):
        result = parse_adguard_line(
            "@@||example.com^"
        )

        self.assertEqual(result, set())

    def test_ignore_adguard_comment(self):
        result = parse_adguard_line(
            "! This is a comment"
        )

        self.assertEqual(result, set())


if __name__ == "__main__":
    unittest.main(verbosity=2)
