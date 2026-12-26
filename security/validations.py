from urllib.parse import urlparse

ALLOWED_HOST = "images.nvidia.com"


def validate_url(url: str) -> str:
    parsed_url = urlparse(url)

    if parsed_url.scheme != "https":
        raise ValueError("Only HTTPS is allowed")

    if parsed_url.hostname != ALLOWED_HOST:
        raise ValueError("Unauthorized domain")

    if parsed_url.username is not None or parsed_url.password is not None:
        raise ValueError("Credentials are not allowed")

    if parsed_url.port not in (None, 443):
        raise ValueError("Unauthorized port")

    return url
