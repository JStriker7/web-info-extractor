# AGENTS.md

## 1. 项目目标与功能

输入一个网页 URL，输出标题、去重后的链接数量和链接列表。

- 用 requests 获取 HTML，默认超时 10 秒。检查 HTTP 状态，命令行捕获请求异常和参数值错误，向标准错误输出原因并以非零状态退出。
- 用 Beautiful Soup 解析 HTML。缺少标题时返回空字符串，无有效链接时返回空列表，数量为 0。
- 提取 `<a href>`，以重定向后的地址为基准，优先采用有效的首个 `<base href>`。补全相对地址后按首次出现顺序去重。
- 只保留 HTTP/HTTPS 链接，过滤空值、纯锚点、异常端口及主机名中含非法百分号编码的地址。

## 2. 项目结构

```text
src/web_info_extractor/
  __init__.py              main() 解析参数、输出结果并处理错误
  extractor.py             PageInfo 保存结果，WebInfoExtractor 获取网页
                           resolve_link 校验链接，parse_html 解析页面
tests/
  conftest.py              自动阻止未模拟的 requests 请求
  test_parser.py           测试标题、链接解析、过滤与去重
  test_http_cli.py         测试请求、编码、重定向、异常和命令行
.python-version            uv 使用的 Python 版本
pyproject.toml             依赖、构建、命令行入口与 Ruff 配置
uv.lock                    锁定依赖版本
.pre-commit-config.yaml    本地 Ruff 检查钩子
.gitignore                 Git 忽略规则
README.md                  项目使用说明（当前为空）
AGENTS.md                  项目级开发指令
```

## 3. 环境与依赖

所有命令均在项目根目录执行。项目要求 Python >=3.13，`.python-version` 指定 3.13。安装 uv 后按锁文件恢复包含开发依赖的环境。

```powershell
uv sync --locked
```

- 运行依赖为 requests、beautifulsoup4。开发组 `dev` 包含 pytest、pytest-cov、Ruff 和 pre-commit。
- 未经授权不得新增第三方依赖。获准后用 `uv add` 管理运行依赖，用 `uv add --dev` 管理开发依赖。同步检查 `pyproject.toml` 和 `uv.lock`，不要手改锁文件。

## 4. 运行示例

将示例地址替换为完整的 HTTP 或 HTTPS 网页 URL。实际运行会访问网络。

```powershell
uv run web-info-extractor https://www.python.org/
```

## 5. Python 编码规范

- 遵循 PEP 8，使用含义明确的变量名和函数名。函数参数和返回值应有类型注解，必要时添加文档字符串。
- 分离 HTTP 请求、HTML 解析和命令行交互。所有请求必须设置超时并处理异常。核心业务代码原则上不超过 150 行。

## 6. 离线测试与覆盖率

- 在 `tests/test_*.py` 中用 pytest 编写测试。每个用例都要验证实际结果、异常或可观察行为。
- 禁止依赖真实网络。使用本地 HTML、Mock、Fake 或 monkeypatch 模拟请求，保留 `conftest.py` 的请求拦截。
- 修改功能时覆盖正常、边界和异常路径。修复缺陷时补充回归测试。

单独运行测试或同时检查业务代码覆盖率。

```powershell
uv run pytest
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
```

语句覆盖率必须达到 100%，分支覆盖率至少 50%，建议维持当前的 100%。分别核对两项指标，不能只看综合 `Cover` 列。禁止用 `pragma: no cover`、排除配置或缩小统计范围人为提高覆盖率。

## 7. Ruff 与 pre-commit

Ruff 目标行宽为 88，启用 E4、E7、E9、F。每个新克隆的仓库在恢复环境后安装一次 Git 钩子。

```powershell
uv run pre-commit install
```

两个本地钩子通过 `uv run --locked` 调用项目中的 Ruff，检查 Python 文件。格式检查使用 `--check`，不自动改写文件。钩子不运行 pytest。

## 8. Git 提交前检查

依次执行以下命令。检查失败时修正问题并复查，确认测试通过、覆盖率达标，再核对待提交差异。

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
git diff --cached
```

## 9. Coding Agent 行为约束

- 开发前阅读本文件和相关代码，按当前阶段要求执行，只修改任务涉及的文件。
- 保留用户已有改动。删除任何文件前须说明具体范围并获得明确授权。
- 完成后说明修改内容、验证命令、实际结果及未验证事项。
- 使用 Git 管理版本。未经用户明确授权，不得自动提交或推送代码。
