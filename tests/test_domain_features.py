"""Unit tests for domain_features module."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from features.domain_features import (
    domain_length,
    has_suspicious_tld,
    digit_in_domain,
    hyphen_in_domain,
    domain_token_count,
    is_ip_domain,
    extract_domain_features,
)

LEGIT = "https://www.amazon.com/books/fiction"
PHISHING = "http://amaz0n-secure.xyz/login"
IP_URL = "http://192.168.1.100/admin"


class TestDomainLength:
    def test_legit(self):
        assert domain_length(LEGIT) > 0

    def test_phishing(self):
        # amaz0n-secure.xyz -> "amaz0n-secure.xyz"
        length = domain_length(PHISHING)
        assert length > 5


class TestHasSuspiciousTld:
    def test_suspicious(self):
        assert has_suspicious_tld("http://fakesite.xyz") == 1
        assert has_suspicious_tld("http://fakesite.tk") == 1
        assert has_suspicious_tld("http://fakesite.ml") == 1

    def test_legitimate(self):
        assert has_suspicious_tld("https://google.com") == 0
        assert has_suspicious_tld("https://bbc.co.uk") == 0


class TestDigitInDomain:
    def test_with_digit(self):
        assert digit_in_domain("http://amaz0n.com") == 1

    def test_without_digit(self):
        assert digit_in_domain("https://amazon.com") == 0


class TestHyphenInDomain:
    def test_with_hyphen(self):
        assert hyphen_in_domain("http://paypal-secure.com") == 1

    def test_without_hyphen(self):
        assert hyphen_in_domain("https://paypal.com") == 0


class TestDomainTokenCount:
    def test_simple(self):
        # "google.com" -> ["google", "com"] = 2
        assert domain_token_count("https://google.com") == 2

    def test_hyphenated(self):
        # "paypal-secure.com" -> ["paypal", "secure", "com"] = 3
        assert domain_token_count("http://paypal-secure.com") == 3


class TestIsIpDomain:
    def test_ip_url(self):
        assert is_ip_domain(IP_URL) == 1

    def test_named_url(self):
        assert is_ip_domain(LEGIT) == 0


class TestExtractDomainFeatures:
    def test_returns_dict(self):
        feat = extract_domain_features(LEGIT, use_network=False)
        assert isinstance(feat, dict)

    def test_all_numeric(self):
        feat = extract_domain_features(LEGIT, use_network=False)
        for key, val in feat.items():
            assert isinstance(val, (int, float)), f"{key} is not numeric: {val}"

    def test_phishing_signals(self):
        feat = extract_domain_features(PHISHING, use_network=False)
        # amaz0n-secure.xyz should trigger suspicious TLD and hyphen
        assert feat["has_suspicious_tld"] == 1
        assert feat["hyphen_in_domain"] == 1
        assert feat["digit_in_domain"] == 1

    def test_no_network_keys_excluded(self):
        feat = extract_domain_features(LEGIT, use_network=False)
        assert "domain_age_days" not in feat
        assert "has_mx_record" not in feat
