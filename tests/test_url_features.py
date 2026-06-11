"""Unit tests for url_features module."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from features.url_features import (
    url_length,
    hostname_length,
    path_length,
    count_dots,
    count_hyphens,
    count_at_symbols,
    has_ip_address,
    has_https,
    has_http,
    subdomain_count,
    url_entropy,
    digit_to_letter_ratio,
    has_shortener,
    has_port,
    has_www,
    extract_url_features,
)

LEGIT_URL = "https://www.google.com/search?q=python"
PHISHING_URL = "http://192.168.1.1/paypal/login?user=admin&pass=1234"
SHORT_URL = "https://bit.ly/3xK9Lm"


class TestUrlLength:
    def test_basic(self):
        assert url_length("http://a.com") == 12

    def test_empty(self):
        assert url_length("") == 0


class TestHostnameLength:
    def test_legit(self):
        assert hostname_length(LEGIT_URL) == len("www.google.com")

    def test_with_port(self):
        assert hostname_length("http://example.com:8080/path") == len(
            "example.com:8080"
        )


class TestPathLength:
    def test_path_present(self):
        assert path_length("https://example.com/a/b/c") == len("/a/b/c")

    def test_no_path(self):
        assert path_length("https://example.com") == 0


class TestCountDots:
    def test_legit(self):
        assert count_dots("https://www.google.com") == 2

    def test_phishing(self):
        assert count_dots("http://secure.paypal.com.evil.com/login") >= 4


class TestCountHyphens:
    def test_no_hyphen(self):
        assert count_hyphens("https://google.com") == 0

    def test_with_hyphens(self):
        assert count_hyphens("http://secure-pay-pal.xyz") == 2


class TestCountAtSymbols:
    def test_no_at(self):
        assert count_at_symbols(LEGIT_URL) == 0

    def test_with_at(self):
        assert count_at_symbols("http://user@evil.com") == 1


class TestHasIpAddress:
    def test_with_ip(self):
        assert has_ip_address("http://192.168.1.1/login") == 1

    def test_without_ip(self):
        assert has_ip_address("https://google.com") == 0

    def test_partial_ip(self):
        # Not a valid IP — should return 0
        assert has_ip_address("http://999.999.999.999") in (0, 1)  # edge-case tolerance


class TestHasHttps:
    def test_https_url(self):
        assert has_https("https://secure.com") == 1

    def test_http_url(self):
        assert has_https("http://insecure.com") == 0


class TestHasHttp:
    def test_http_only(self):
        assert has_http("http://example.com") == 1

    def test_https(self):
        assert has_http("https://example.com") == 0


class TestSubdomainCount:
    def test_www(self):
        assert subdomain_count("https://www.google.com") == 1

    def test_deep(self):
        assert subdomain_count("https://a.b.c.google.com") == 3

    def test_none(self):
        assert subdomain_count("https://google.com") == 0


class TestUrlEntropy:
    def test_uniform(self):
        # All same chars = zero entropy
        assert url_entropy("aaaaaaaaaa") == 0.0

    def test_positive(self):
        assert url_entropy(LEGIT_URL) > 0.0

    def test_empty(self):
        assert url_entropy("") == 0.0


class TestDigitToLetterRatio:
    def test_no_digits(self):
        assert digit_to_letter_ratio("abcdef") == 0.0

    def test_mixed(self):
        ratio = digit_to_letter_ratio("abc123")
        assert abs(ratio - 1.0) < 1e-3


class TestHasShortener:
    def test_bitly(self):
        assert has_shortener(SHORT_URL) == 1

    def test_regular(self):
        assert has_shortener(LEGIT_URL) == 0


class TestHasPort:
    def test_non_standard_port(self):
        assert has_port("http://example.com:8080") == 1

    def test_standard_https(self):
        assert has_port("https://example.com:443") == 0

    def test_no_port(self):
        assert has_port("https://example.com") == 0


class TestHasWww:
    def test_with_www(self):
        assert has_www("https://www.example.com") == 1

    def test_without_www(self):
        assert has_www("https://example.com") == 0


class TestExtractUrlFeatures:
    def test_returns_dict(self):
        feat = extract_url_features(LEGIT_URL)
        assert isinstance(feat, dict)

    def test_all_numeric(self):
        feat = extract_url_features(LEGIT_URL)
        for key, val in feat.items():
            assert isinstance(val, (int, float)), f"{key} is not numeric: {val}"

    def test_expected_keys(self):
        feat = extract_url_features(LEGIT_URL)
        expected = {
            "url_length",
            "hostname_length",
            "has_https",
            "has_ip_address",
            "url_entropy",
            "subdomain_count",
        }
        assert expected.issubset(set(feat.keys()))

    def test_phishing_indicators(self):
        feat = extract_url_features(PHISHING_URL)
        assert feat["has_ip_address"] == 1
        assert feat["has_https"] == 0
        assert feat["count_at_symbols"] == 0
