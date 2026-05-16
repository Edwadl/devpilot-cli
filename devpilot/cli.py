"""
命令行入口模块

定义 DevPilot CLI 的所有子命令和选项，使用 Click 框架实现。
支持 review、decompose、diagnose、metrics、config 五个核心命令。
"""

import click
from devpilot import __version__
from devpilot.formatter import (
    console,
    print_banner,
    print_success,
    print_error,
    print_config_table,
)


@click.group()
@click.version_option(version=__version__, prog_name="devpilot", message="%(prog)s %(version)s")
def cli():
    """✈️  DevPilot CLI - AI 驱动的研发效能命令行工具

    面向开发团队的轻量级 CLI 工具，利用 AI 大模型能力提升日常研发效率。
    设计理念来源于平台工程——"开发者自助服务"。
    """
    pass


# ────────────────────── review 命令 ──────────────────────


@cli.command()
@click.argument("file", type=click.Path(exists=True))
@click.option("--stream", is_flag=True, help="启用流式输出（实验性）")
def review(file: str, stream: bool):
    """🔍 AI 代码审查

    读取代码文件，利用 AI 给出优化建议、潜在 Bug 和安全风险分析。

    \b
    示例:
      devpilot review src/main.py
      devpilot review ./app.js
    """
    from devpilot.review import run_review

    result = run_review(file, stream=stream)
    if result:
        print_success("代码审查完成！")


# ────────────────────── decompose 命令 ──────────────────────


@cli.command()
@click.argument("text", required=False)
@click.option("-f", "--file", "file_path", type=click.Path(exists=True), help="从文件读取需求描述")
def decompose(text: str, file_path: str):
    """📋 需求智能拆解

    输入需求描述，AI 输出用户故事、功能点和验收标准。

    \b
    示例:
      devpilot decompose "实现用户登录功能"
      devpilot decompose -f requirement.txt
    """
    from devpilot.decompose import run_decompose

    if not text and not file_path:
        click.echo("❌ 请提供需求描述文本或使用 -f 指定需求文件")
        return

    result = run_decompose(requirement=text, file_path=file_path)
    if result:
        print_success("需求拆解完成！")


# ────────────────────── diagnose 命令 ──────────────────────


@cli.command()
@click.argument("error_log", required=False)
@click.option("-f", "--file", "file_path", type=click.Path(exists=True), help="从文件读取错误日志")
def diagnose(error_log: str, file_path: str):
    """🩺 故障智能诊断

    输入错误日志，AI 分析可能原因和解决方案。

    \b
    示例:
      devpilot diagnose "TypeError: cannot read property of undefined"
      devpilot diagnose -f error.log
    """
    from devpilot.diagnose import run_diagnose

    if not error_log and not file_path:
        click.echo("❌ 请提供错误日志文本或使用 -f 指定日志文件")
        return

    result = run_diagnose(error_log=error_log, file_path=file_path)
    if result:
        print_success("故障诊断完成！")


# ────────────────────── metrics 命令 ──────────────────────


@cli.command()
@click.argument("repo_path", type=click.Path(exists=True), default=".")
def metrics(repo_path: str):
    """📊 效能度量分析

    分析 Git 仓库，输出提交频率、代码变更量、贡献者统计等指标。

    \b
    示例:
      devpilot metrics .
      devpilot metrics /path/to/repo
    """
    from devpilot.metrics import run_metrics

    result = run_metrics(repo_path)
    if result:
        print_success("效能度量分析完成！")


# ────────────────────── config 命令 ──────────────────────


@cli.command()
@click.option("--init", "do_init", is_flag=True, help="交互式初始化配置")
@click.option("--api-key", help="设置 API Key")
@click.option("--base-url", help="设置 API Base URL")
@click.option("--model", help="设置默认模型")
@click.option("--list", "do_list", is_flag=True, help="列出当前配置")
@click.option("--delete", "delete_key", help="删除指定配置项")
def config(do_init: bool, api_key: str, base_url: str, model: str, do_list: bool, delete_key: str):
    """⚙️  配置管理

    设置 API Key、模型选择等配置项。

    \b
    示例:
      devpilot config --init
      devpilot config --api-key sk-xxx
      devpilot config --base-url https://api.deepseek.com/v1
      devpilot config --model deepseek-chat
      devpilot config --list
    """
    from devpilot.config import ConfigManager

    cfg = ConfigManager()

    # 交互式初始化
    if do_init:
        console.print("\n🛠️  [bold]DevPilot 配置初始化[/bold]\n")

        api_key_input = click.prompt("🔑 请输入 API Key", type=str, hide_input=True)
        base_url_input = click.prompt(
            "🌐 请输入 API Base URL (回车使用 OpenAI 默认地址)",
            type=str,
            default="",
            show_default=False,
        )
        model_input = click.prompt(
            "🤖 请输入默认模型 (回车使用 gpt-4o-mini)",
            type=str,
            default="",
            show_default=False,
        )

        cfg.init_config(
            api_key=api_key_input,
            base_url=base_url_input or None,
            model=model_input or None,
        )

        # 显示配置摘要
        console.print()
        print_success("配置初始化完成！")
        current = cfg.list_all()
        print_config_table(current)
        return

    # 设置各项配置
    if api_key:
        cfg.set("api_key", api_key)
        print_success("API Key 已设置")

    if base_url:
        cfg.set("base_url", base_url)
        print_success(f"Base URL 已设置为: {base_url}")

    if model:
        cfg.set("model", model)
        print_success(f"默认模型已设置为: {model}")

    if delete_key:
        if cfg.delete(delete_key):
            print_success(f"配置项 '{delete_key}' 已删除")
        else:
            print_error(f"配置项 '{delete_key}' 不存在")

    # 列出配置
    if do_list or not any([api_key, base_url, model, delete_key]):
        current = cfg.list_all()
        print_config_table(current)


# ────────────────────── 入口 ──────────────────────


def main():
    """CLI 主入口函数"""
    cli()


if __name__ == "__main__":
    main()
