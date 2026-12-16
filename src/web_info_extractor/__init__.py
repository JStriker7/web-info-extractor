import argparse

import requests

from .extractor import WebInfoExtractor


def main() -> None:
    """读取命令行 URL 并打印网页信息。"""
    parser = argparse.ArgumentParser(description="提取网页标题和超链接")
    parser.add_argument("url", help="完整的 HTTP 或 HTTPS 网页地址")
    args = parser.parse_args()
    try:
        info = WebInfoExtractor().extract(args.url)
    except (requests.RequestException, ValueError) as error:
        parser.exit(1, f"获取网页失败：{error}\n")

    print(f"标题：{info.title}")
    print(f"链接数量：{info.link_count}")
    print("链接列表：")
    for link in info.links:
        print(link)
