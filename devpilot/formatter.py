"""
输出格式化模块

使用 Rich 库美化终端输出，提供统一、美观的结果展示格式。
包括代码审查结果、需求拆解结果、故障诊断结果和效能度量报告的格式化。
"""

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

console = Console()


def print_banner():
    """打印 DevPilot 启动横幅"""
    banner = Text()
    banner.append("✈️  DevPilot CLI", style="bold cyan")
    banner.append(" v0.1.0", style="dim")
    banner.append("\n   AI-Powered DevEfficiency Toolkit", style="italic dim")
    console.print(Panel(banner, border_style="cyan", padding=(1, 2)))


def print_success(message: str):
    """打印成功消息

    Args:
        message: 成功消息内容
    """
    console.print(f"✅ {message}", style="green")


def print_error(message: str):
    """打印错误消息

    Args:
        message: 错误消息内容
    """
    console.print(f"❌ {message}", style="bold red")


def print_warning(message: str):
    """打印警告消息

    Args:
        message: 警告消息内容
    """
    console.print(f"⚠️  {message}", style="yellow")


def print_info(message: str):
    """打印信息消息

    Args:
        message: 信息消息内容
    """
    console.print(f"ℹ️  {message}", style="blue")


def print_review_result(result: str, file_path: str):
    """格式化输出代码审查结果

    Args:
        result: AI 审查结果文本
        file_path: 被审查的文件路径
    """
    console.print()
    console.print(
        Panel(
            f"🔍 代码审查报告",
            style="bold cyan",
            border_style="cyan",
        )
    )
    console.print(f"📄 文件: [bold]{file_path}[/bold]")
    console.print("─" * 60)
    console.print(Markdown(result))
    console.print("─" * 60)
    console.print()


def print_decompose_result(result: str, requirement: str):
    """格式化输出需求拆解结果

    Args:
        result: AI 拆解结果文本
        requirement: 原始需求描述
    """
    console.print()
    console.print(
        Panel(
            "📋 需求智能拆解报告",
            style="bold green",
            border_style="green",
        )
    )
    # 截断显示原始需求
    display_req = requirement if len(requirement) <= 100 else requirement[:100] + "..."
    console.print(f"📝 原始需求: [italic]{display_req}[/italic]")
    console.print("─" * 60)
    console.print(Markdown(result))
    console.print("─" * 60)
    console.print()


def print_diagnose_result(result: str, log_source: str):
    """格式化输出故障诊断结果

    Args:
        result: AI 诊断结果文本
        log_source: 错误日志来源描述
    """
    console.print()
    console.print(
        Panel(
            "🩺 故障智能诊断报告",
            style="bold red",
            border_style="red",
        )
    )
    console.print(f"📋 日志来源: [bold]{log_source}[/bold]")
    console.print("─" * 60)
    console.print(Markdown(result))
    console.print("─" * 60)
    console.print()


def print_metrics_table(metrics: dict):
    """格式化输出效能度量指标

    以表格形式展示 Git 仓库的各项效能指标。

    Args:
        metrics: 效能指标字典，包含各项统计数据
    """
    console.print()
    console.print(
        Panel(
            "📊 研发效能度量报告",
            style="bold magenta",
            border_style="magenta",
        )
    )

    # ── 基础概览表 ──
    overview_table = Table(
        title="🏗️ 仓库概览",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
    )
    overview_table.add_column("指标", style="bold")
    overview_table.add_column("值", style="green")

    overview_items = [
        ("分析仓库", metrics.get("repo_path", "N/A")),
        ("分析周期", f"{metrics.get('first_commit_date', 'N/A')} ~ {metrics.get('last_commit_date', 'N/A')}"),
        ("总提交数", str(metrics.get("total_commits", 0))),
        ("活跃贡献者", str(metrics.get("total_contributors", 0))),
        ("分析分支", metrics.get("branch", "main")),
    ]
    for label, value in overview_items:
        overview_table.add_row(label, value)

    console.print(overview_table)
    console.print()

    # ── 提交频率表 ──
    freq_table = Table(
        title="📈 提交频率",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
    )
    freq_table.add_column("指标", style="bold")
    freq_table.add_column("值", style="green")

    freq_items = [
        ("日均提交", f"{metrics.get('avg_daily_commits', 0):.2f}"),
        ("周均提交", f"{metrics.get('avg_weekly_commits', 0):.2f}"),
        ("月均提交", f"{metrics.get('avg_monthly_commits', 0):.2f}"),
        ("提交活跃天数", str(metrics.get("active_days", 0))),
    ]
    for label, value in freq_items:
        freq_table.add_row(label, value)

    console.print(freq_table)
    console.print()

    # ── 代码变更量表 ──
    change_table = Table(
        title="📝 代码变更",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
    )
    change_table.add_column("指标", style="bold")
    change_table.add_column("值", style="green")

    change_items = [
        ("总新增行数", f"+{metrics.get('total_insertions', 0)}"),
        ("总删除行数", f"-{metrics.get('total_deletions', 0)}"),
        ("净增行数", f"{metrics.get('total_insertions', 0) - metrics.get('total_deletions', 0):+d}"),
        ("变更文件数", str(metrics.get("total_files_changed", 0))),
    ]
    for label, value in change_items:
        change_table.add_row(label, value)

    console.print(change_table)
    console.print()

    # ── 贡献者排行表 ──
    contributors = metrics.get("top_contributors", [])
    if contributors:
        contrib_table = Table(
            title="👥 贡献者排行 (Top 5)",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold cyan",
        )
        contrib_table.add_column("排名", style="bold", justify="center")
        contrib_table.add_column("贡献者", style="bold")
        contrib_table.add_column("提交数", style="green", justify="right")
        contrib_table.add_column("占比", style="yellow", justify="right")

        total = metrics.get("total_commits", 1)
        for idx, (name, count) in enumerate(contributors[:5], 1):
            pct = count / total * 100
            contrib_table.add_row(str(idx), name, str(count), f"{pct:.1f}%")

        console.print(contrib_table)
        console.print()


def print_config_table(config: dict):
    """格式化输出当前配置

    Args:
        config: 配置字典
    """
    console.print()
    table = Table(
        title="⚙️ 当前配置",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("配置项", style="bold")
    table.add_column("值", style="green")

    if not config:
        console.print("[dim]暂无配置项。运行 `devpilot config --init` 进行初始化。[/dim]")
    else:
        for key, value in config.items():
            table.add_row(key, str(value) if value else "[dim]未设置[/dim]")
        console.print(table)

    console.print()
