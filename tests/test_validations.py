import pytest
from security.validations import validate_url


def test_valid_url():
    url = "https://images.nvidia.com/report.pdf"
    assert validate_url(url) == url


def test_invalid_host():
    url = "https://google.com/report.pdf"

    with pytest.raises(ValueError):
        validate_url(url)