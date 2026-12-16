import re
from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


@dataclass
class PageInfo:
    """网页标题和按首次出现顺序排列的唯一链接。"""

    title: str
    links: list[str]

    @property
    def link_count(self) -> int:
        return len(self.links)


def resolve_link(base_url: str, href: str) -> str | None:
    """补全相对地址，跳过空值、纯页内锚点和无效地址。"""
    href = href.strip()
    if not href or href.startswith("#"):
        return None
    try:
        raw = urlsplit(href)
        if (raw.scheme or href.startswith("//")) and not raw.hostname:
            return None
        url = urljoin(base_url, href)
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            return None
        if any(char.isspace() for char in parts.netloc):
            return None
        if re.search(r"%(?![0-9A-Fa-f]{2})", parts.hostname):
            return None
        # 读取端口时，标准库会检查格式和范围。
        _ = parts.port
    except ValueError:
        return None
    return url


def parse_html(html: str | bytes, base_url: str) -> PageInfo:
    """解析 HTML，以文档基准地址补全链接并按原顺序去重。"""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    base = soup.find("base", href=True)
    if base:
        base_url = resolve_link(base_url, str(base["href"])) or base_url

    links: dict[str, None] = {}
    for tag in soup.find_all("a", href=True):
        link = resolve_link(base_url, str(tag["href"]))
        if link:
            links[link] = None
    return PageInfo(title, list(links))


class WebInfoExtractor:
    """获取网页并提取标题和链接。"""

    def __init__(self, timeout: float = 10.0) -> None:
        self.timeout = timeout

    def fetch(self, url: str) -> requests.Response:
        """获取页面，将网络异常和 HTTP 错误交给调用方处理。"""
        response = requests.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response

    def extract(self, url: str) -> PageInfo:
        """使用重定向后的地址解析页面，优先采用响应头指定的编码。"""
        response = self.fetch(url)
        content_type = response.headers.get("Content-Type", "").lower()
        html = response.text if "charset=" in content_type else response.content
        return parse_html(html, response.url)
