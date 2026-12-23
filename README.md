# web-info-extractor

一个 Python 命令行工具。输入单个网页 URL，即可查看网页标题、去重后的链接数量和链接列表。工具只解析服务器返回的 HTML，不执行 JavaScript，也不逐个访问提取出的链接。

## 功能特点

- 使用 requests 获取页面，默认超时为 10 秒。请求失败时向标准错误输出原因，并以非零状态退出。
- 使用 Beautiful Soup 提取 `<title>` 和 `<a href>`。缺少标题时显示空标题，没有有效链接时数量为 0。
- 以重定向后的页面地址补全相对链接。若首个 `<base href>` 有效，则优先使用它。
- 仅保留 HTTP/HTTPS 链接，过滤空地址、纯锚点、异常端口和主机名中含非法百分号编码的地址。
- 按补全后的 URL 字符串去重，保留首次出现的顺序。

## 环境要求

- Python 3.13 或更高版本。项目的 `.python-version` 指定 3.13。
- 使用 uv 管理环境、运行命令和构建软件包。克隆仓库需要 Git。
- 访问目标网页需要网络。依赖安装完成后，自动化测试可离线运行。

## 安装与依赖恢复

以下命令使用 PowerShell。已有本地仓库时，直接进入项目根目录执行 `uv sync --locked`。

```powershell
git clone https://github.com/JStriker7/web-info-extractor.git
cd web-info-extractor
uv sync --locked
```

uv 按 `uv.lock` 创建或同步 `.venv`，安装项目、运行依赖和默认开发组。后续命令均在项目根目录执行，无需手动激活虚拟环境。

## 命令行示例

```powershell
uv run web-info-extractor --help
uv run web-info-extractor "https://www.python.org/"
```

将示例地址替换为目标网页的完整 URL。含有 `&` 等字符的地址请保留引号。输出依次为标题、链接数量和链接列表，每个链接占一行。

## 项目结构

```text
web-info-extractor/
├── src/web_info_extractor/
│   ├── __init__.py          命令行入口与输出
│   └── extractor.py         网页获取、HTML 解析和链接处理
├── tests/
│   ├── conftest.py          拦截未模拟的 HTTP 请求
│   ├── test_parser.py       页面解析与 URL 测试
│   └── test_http_cli.py     HTTP 请求与命令行测试
├── .python-version          开发环境的 Python 版本
├── .pre-commit-config.yaml  提交前的 Ruff 检查
├── pyproject.toml           项目元数据、依赖、入口与构建配置
├── uv.lock                  依赖锁文件
├── AGENTS.md                项目开发规范
└── README.md                使用说明
```

## 自动化测试

测试使用本地 HTML 和模拟的 HTTP 响应。恢复环境后，可选择运行全部测试或同时生成覆盖率报告。

```powershell
uv run pytest
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
```

业务代码的语句覆盖率要求为 100%，分支覆盖率至少为 50%，建议保持 100%。

## 构建与安装 Python 软件包

需要生成分发包时，在项目根目录执行以下命令。

```powershell
uv build
Get-ChildItem .\dist
```

构建成功后，`dist/` 中会包含源码分发包（`.tar.gz`）和 wheel（`.whl`）。以下示例用独立环境安装当前版本的 wheel，并检查命令行入口。版本变更后请使用实际生成的文件名。

```powershell
uv venv .venv-wheel --python 3.13
uv pip install --python .\.venv-wheel\Scripts\python.exe .\dist\web_info_extractor-0.1.0-py3-none-any.whl
.\.venv-wheel\Scripts\web-info-extractor.exe --help
```
