import sys
from unittest.mock import Mock

import pytest
import requests

from web_info_extractor import WebInfoExtractor, main

URL = "https://example.org/start"


@pytest.fixture(autouse=True)
def http_get(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """拦截请求，使用真实 Response 处理状态码和编码。"""
    response = requests.Response()
    response.status_code = 200
    response.url = "https://example.org/final/"
    response._content = b""
    get = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", get)
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", URL])
    return get


def test_redirect_and_header_encoding(http_get: Mock) -> None:
    response = http_get.return_value
    response.headers["Content-Type"] = "text/html; Charset=gbk"
    response.encoding = "gbk"
    response._content = '<title>中文</title><a href="next">N</a>'.encode("gbk")
    info = WebInfoExtractor(timeout=2.5).extract(URL)
    http_get.assert_called_once_with(URL, timeout=2.5)
    assert info.title == "中文"
    assert info.links == ["https://example.org/final/next"]


def test_html_encoding_without_header_charset(http_get: Mock) -> None:
    response = http_get.return_value
    response.headers["Content-Type"] = "text/html"
    response.encoding = "iso-8859-1"
    response._content = '<meta charset="utf-8"><title>资料</title>'.encode()
    assert WebInfoExtractor().extract(URL).title == "资料"


def test_http_404(http_get: Mock) -> None:
    http_get.return_value.status_code = 404
    with pytest.raises(requests.HTTPError, match="404") as error:
        WebInfoExtractor().extract(URL)
    assert error.value.response is http_get.return_value


@pytest.mark.parametrize("failure", [requests.Timeout, requests.ConnectionError])
def test_network_failure(http_get: Mock, failure: type[Exception]) -> None:
    http_get.side_effect = failure("offline")
    with pytest.raises(failure, match="offline"):
        WebInfoExtractor().extract(URL)
    http_get.assert_called_once_with(URL, timeout=10.0)


def test_cli_output(http_get: Mock, capsys: pytest.CaptureFixture[str]) -> None:
    http_get.return_value._content = (
        b'<title>Demo</title><a href="/z">Z</a><a href="/a">A</a>'
        b'<a href="/z">Z</a>'
    )
    main()
    http_get.assert_called_once_with(URL, timeout=10.0)
    output = capsys.readouterr()
    assert output.out == (
        "标题：Demo\n链接数量：2\n链接列表：\n"
        "https://example.org/z\nhttps://example.org/a\n"
    )
    assert output.err == ""


def test_cli_empty_page(capsys: pytest.CaptureFixture[str]) -> None:
    main()
    assert capsys.readouterr().out == "标题：\n链接数量：0\n链接列表：\n"


@pytest.mark.parametrize("failure", [requests.Timeout, ValueError])
def test_cli_failure(
    http_get: Mock, capsys: pytest.CaptureFixture[str], failure: type[Exception]
) -> None:
    http_get.side_effect = failure("bad request")
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 1
    output = capsys.readouterr()
    assert output.out == ""
    assert output.err == "获取网页失败：bad request\n"


def test_cli_missing_url(http_get: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["web-info-extractor"])
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 2
    http_get.assert_not_called()
