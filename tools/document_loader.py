from pathlib import Path
from tempfile import NamedTemporaryFile

import requests

from security.validations import validate_url


# Configuration
MAX_FILE_SIZE = 25 * 1024 * 1024
CHUNK_SIZE = 64 * 1024
DOWNLOAD_DIR = Path("data/downloads")

NVIDIA_URL = (
    "https://images.nvidia.com/aem-dam/en-zz/"
    "Solutions/data-center/"
    "nvidia-ampere-architecture-whitepaper.pdf"
)


# 1. Create download directory
def create_download_directory() -> None:
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


# 2. Send HTTP request
def fetch_document(url: str) -> requests.Response:
    validated_url = validate_url(url)

    return requests.get(
        validated_url,
        timeout=10,
        stream=True,
        allow_redirects=False
    )


# 3. Validate HTTP response
def validate_response(response: requests.Response) -> None:
    if response.status_code != 200:
        raise ValueError(
            f"Download unsuccessful: {response.status_code}"
        )

    print("HTTP status validation passed")


# 4. Validate declared file size
def validate_file_size(response: requests.Response) -> None:
    file_size = response.headers.get("Content-Length")

    if file_size is not None:
        if int(file_size) > MAX_FILE_SIZE:
            raise ValueError("File exceeds 25 MiB limit")

    print("File size header check passed")


# 5. Download file in chunks
def download_chunks(response, file) -> int:
    total_bytes = 0

    for chunk in response.iter_content(chunk_size=CHUNK_SIZE):

        if chunk:
            total_bytes += len(chunk)

            if total_bytes > MAX_FILE_SIZE:
                raise ValueError("Download exceeds 25 MiB")

            file.write(chunk)

    return total_bytes


# 6. Validate PDF signature
def validate_pdf_signature(file_path: Path) -> None:
    with open(file_path, "rb") as file:
        signature = file.read(5)

    if signature != b"%PDF-":
        raise ValueError("Invalid PDF signature")

    print("PDF signature validation passed")


# 7. Main download controller
def download_pdf(url: str) -> Path:
    create_download_directory()

    file_path = DOWNLOAD_DIR / "nvidia_report.pdf"
    temp_path = None

    try:
        with fetch_document(url) as response:

            print("Status:", response.status_code)
            print("Content Type:", response.headers.get("Content-Type"))
            print("File Size:", response.headers.get("Content-Length"))

            validate_response(response)
            validate_file_size(response)

            with NamedTemporaryFile(
                mode="wb",
                dir=DOWNLOAD_DIR,
                suffix=".tmp",
                delete=False
            ) as file:

                temp_path = Path(file.name)
                total_bytes = download_chunks(response, file)

        validate_pdf_signature(temp_path)

        temp_path.replace(file_path)

        print("Download successful")
        print("Total bytes:", total_bytes)
        print("Size in MiB:", round(total_bytes / 1024**2, 2))
        print("Saved to:", file_path)

        return file_path

    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


# 8. Entry point
if __name__ == "__main__":
    download_pdf(NVIDIA_URL)