import pytest
import requests


@pytest.fixture(autouse=True)
def block_http(monkeypatch: pytest.MonkeyPatch) -> None:
    """未被模拟的 Requests 调用必须在发送前失败。"""
    monkeypatch.delattr(requests.Session, "send")
