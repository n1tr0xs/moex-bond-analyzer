from dataclasses import dataclass
import requests
from packaging.version import Version

from .version import APP_VERSION, REPO_OWNER, REPO_NAME, RELEASE_ASSET


@dataclass(frozen=True)
class ReleaseInfo:
    version: str
    release_url: str
    download_url: str
    notes: str


def get_latest_release():
    api_url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/releases/latest"
    response = requests.get(
        api_url,
        headers={
            "Accept": "pplication/vnd.github+json",
            "User-agent": "MOEX bond analyzer updater",
        },
    )
    data = response.json()

    assets = data.get("assets", [])
    asset = next(
        (item for item in assets if item["name"] == RELEASE_ASSET),
        None,
    )
    if asset is None:
        raise RuntimeError(f"Не найден ресурс обновления: {RELEASE_ASSET}")

    return ReleaseInfo(
        version=data["tag_name"],
        release_url=data["html_url"],
        download_url=asset["browser_download_url"],
        notes=data.get("body", "")
    )


def check_for_updates():
    release = get_latest_release()
    latest_version = Version(release.version)
    current_version = Version(APP_VERSION)
    if latest_version > current_version:
        return release
