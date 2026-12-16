import pytest

from web_info_extractor.extractor import parse_html, resolve_link

PAGE = "https://example.org/docs/index.html"


def test_title_and_links() -> None:
    html = """
    <title>  新闻 &amp; 资料  </title>
    <a href=" http://news.example.org/ ">新闻</a>
    <a href="https://example.org/data">资料</a>
    """
    info = parse_html(html, PAGE)
    assert info.title == "新闻 & 资料"
    assert info.links == ["http://news.example.org/", "https://example.org/data"]
    assert info.link_count == 2


def test_missing_title_preserves_links() -> None:
    info = parse_html('<a href="/about">About</a>', PAGE)
    assert info.title == ""
    assert info.links == ["https://example.org/about"]


@pytest.mark.parametrize("html", ["", "<a>text</a>", '<a href="#top">top</a>'])
def test_no_links(html: str) -> None:
    info = parse_html(html, PAGE)
    assert info.links == []
    assert info.link_count == 0


def test_first_occurrence_after_resolution() -> None:
    html = """
    <a href="../z">Z</a><a href="/a">A</a>
    <a href="https://example.org/z">Z again</a>
    <a href="/a">A again</a><a href="./b">B</a>
    """
    info = parse_html(html, PAGE)
    assert info.links == [
        "https://example.org/z",
        "https://example.org/a",
        "https://example.org/docs/b",
    ]
    assert info.link_count == 3


@pytest.mark.parametrize(
    ("base", "expected"),
    [
        ("../assets/", "https://example.org/assets/file"),
        ("https://cdn.example.org/", "https://cdn.example.org/file"),
        ("javascript:void(0)", "https://example.org/docs/file"),
    ],
)
def test_document_base(base: str, expected: str) -> None:
    html = f'<base href="{base}"><base href="/ignored/"><a href="file">F</a>'
    assert parse_html(html, PAGE).links == [expected]


@pytest.mark.parametrize(
    ("href", "expected"),
    [
        ("?q=1", PAGE + "?q=1"),
        ("//cdn.example.org/x", "https://cdn.example.org/x"),
        ("http://[::1]:65535/a#b", "http://[::1]:65535/a#b"),
    ],
)
def test_valid_links(href: str, expected: str) -> None:
    assert resolve_link(PAGE, href) == expected


@pytest.mark.parametrize(
    "href",
    [
        "",
        "   ",
        " #top ",
        "mailto:a@example.org",
        "tel:123",
        "javascript:void(0)",
        "ftp://example.org/a",
        "https:///path",
        "//",
        "https://bad host/",
        "https://[::1",
        "http://example.org:abc",
        "https://example.org:65536",
        "https://example.org:-1",
    ],
)
def test_invalid_link_does_not_hide_next_link(href: str) -> None:
    html = f'<a href="{href}">bad</a><a href="/ok">ok</a>'
    assert parse_html(html, PAGE).links == ["https://example.org/ok"]


def test_invalid_host_escape() -> None:
    assert resolve_link(PAGE, "https://bad%zz.example/path") is None


@pytest.mark.parametrize("host", ["bad%", "bad%a", "bad%1g", "ok%41%zz.example"])
def test_malformed_host_escapes(host: str) -> None:
    assert resolve_link(PAGE, f"//{host}/path") is None


@pytest.mark.parametrize(
    "url",
    [
        "https://%65xample.org/a%20b?q=%2F#part%20one",
        "https://%4A%4b.example:8443/path",
        "http://[fe80::1%25eth0]/",
    ],
)
def test_valid_escapes_preserved(url: str) -> None:
    assert resolve_link(PAGE, url) == url
