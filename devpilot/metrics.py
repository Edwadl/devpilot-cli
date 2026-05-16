"""
效能度量分析模块

分析 Git 仓库的提交数据，输出提交频率、代码变更量、贡献者统计等效能指标。
通过 subprocess 调用 git 命令获取数据，无需额外依赖。
"""

import subprocess
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
from collections import Counter

from devpilot.formatter import console, print_metrics_table, print_error, print_info


def _run_git_command(repo_path: str, args: list[str]) -> str:
    """在指定仓库路径下执行 git 命令

    Args:
        repo_path: Git 仓库路径
        args: git 命令参数列表

    Returns:
        命令输出字符串

    Raises:
        RuntimeError: 命令执行失败时抛出
    """
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode != 0:
            raise RuntimeError(f"git 命令执行失败: {result.stderr.strip()}")
        return result.stdout.strip()
    except FileNotFoundError:
        raise RuntimeError("未找到 git 命令，请确保已安装 Git 并添加到 PATH")
    except subprocess.TimeoutExpired:
        raise RuntimeError("git 命令执行超时")


def _validate_git_repo(repo_path: str) -> bool:
    """验证路径是否为有效的 Git 仓库

    Args:
        repo_path: 待验证的路径

    Returns:
        是否为有效的 Git 仓库
    """
    try:
        _run_git_command(repo_path, ["rev-parse", "--git-dir"])
        return True
    except RuntimeError:
        return False


def _get_current_branch(repo_path: str) -> str:
    """获取当前分支名

    Args:
        repo_path: 仓库路径

    Returns:
        当前分支名
    """
    try:
        return _run_git_command(repo_path, ["branch", "--show-current"])
    except RuntimeError:
        return "unknown"


def _get_total_commits(repo_path: str) -> int:
    """获取总提交数

    Args:
        repo_path: 仓库路径

    Returns:
        总提交数
    """
    try:
        output = _run_git_command(
            repo_path, ["rev-list", "--count", "HEAD"]
        )
        return int(output)
    except (RuntimeError, ValueError):
        return 0


def _get_commit_date_range(repo_path: str) -> tuple[str, str]:
    """获取首次提交和最近提交的日期

    Args:
        repo_path: 仓库路径

    Returns:
        元组 (首次提交日期, 最近提交日期)，格式 YYYY-MM-DD
    """
    try:
        # 最近提交日期
        last_date = _run_git_command(
            repo_path,
            ["log", "-1", "--format=%ai", "--date=short"],
        ).split()[0]

        # 首次提交日期
        first_date = _run_git_command(
            repo_path,
            ["log", "--reverse", "-1", "--format=%ai", "--date=short"],
        ).split()[0]

        return first_date, last_date
    except RuntimeError:
        return "N/A", "N/A"


def _get_contributors(repo_path: str) -> list[tuple[str, int]]:
    """获取贡献者及其提交数

    Args:
        repo_path: 仓库路径

    Returns:
        贡献者列表，按提交数降序排列，格式 [(名称, 提交数), ...]
    """
    try:
        output = _run_git_command(
            repo_path,
            ["shortlog", "-sn", "HEAD"],
        )
        contributors = []
        for line in output.split("\n"):
            if line.strip():
                parts = line.strip().split("\t")
                if len(parts) == 2:
                    count = int(parts[0])
                    name = parts[1]
                    contributors.append((name, count))
        return contributors
    except RuntimeError:
        return []


def _get_commit_dates(repo_path: str) -> list[str]:
    """获取所有提交的日期列表

    Args:
        repo_path: 仓库路径

    Returns:
        日期字符串列表，格式 YYYY-MM-DD
    """
    try:
        output = _run_git_command(
            repo_path,
            ["log", "--format=%ad", "--date=short", "HEAD"],
        )
        return [d.strip() for d in output.split("\n") if d.strip()]
    except RuntimeError:
        return []


def _get_code_changes(repo_path: str) -> tuple[int, int, int]:
    """获取代码变更统计（新增行数、删除行数、变更文件数）

    Args:
        repo_path: 仓库路径

    Returns:
        元组 (新增行数, 删除行数, 变更文件数)
    """
    try:
        output = _run_git_command(
            repo_path,
            ["log", "--oneline", "--numstat", "HEAD"],
        )
        insertions = 0
        deletions = 0
        files = set()

        for line in output.split("\n"):
            parts = line.strip().split("\t")
            if len(parts) == 3:
                try:
                    ins = int(parts[0]) if parts[0] != "-" else 0
                    dels = int(parts[1]) if parts[1] != "-" else 0
                    insertions += ins
                    deletions += dels
                    if parts[2] != "-":
                        files.add(parts[2])
                except ValueError:
                    continue

        return insertions, deletions, len(files)
    except RuntimeError:
        return 0, 0, 0


def run_metrics(repo_path: str) -> Optional[dict]:
    """执行效能度量分析

    分析指定 Git 仓库的提交数据，计算各项效能指标，
    并格式化输出度量报告。

    Args:
        repo_path: Git 仓库路径

    Returns:
        效能指标字典，失败时返回 None
    """
    # 1. 验证路径
    abs_path = os.path.abspath(repo_path)
    if not Path(abs_path).exists():
        print_error(f"路径不存在: {abs_path}")
        return None

    # 2. 验证是否为 Git 仓库
    if not _validate_git_repo(abs_path):
        print_error(f"不是有效的 Git 仓库: {abs_path}")
        return None

    print_info(f"正在分析仓库 [bold]{abs_path}[/bold]...")

    try:
        # 3. 收集数据
        branch = _get_current_branch(abs_path)
        total_commits = _get_total_commits(abs_path)
        first_date, last_date = _get_commit_date_range(abs_path)
        contributors = _get_contributors(abs_path)
        commit_dates = _get_commit_dates(abs_path)
        insertions, deletions, files_changed = _get_code_changes(abs_path)

        # 4. 计算频率指标
        active_days = len(set(commit_dates))

        if first_date != "N/A" and last_date != "N/A":
            try:
                start = datetime.strptime(first_date, "%Y-%m-%d")
                end = datetime.strptime(last_date, "%Y-%m-%d")
                total_days = max((end - start).days + 1, 1)
                total_weeks = max(total_days / 7, 0.1)
                total_months = max(total_days / 30, 0.1)

                avg_daily = total_commits / total_days
                avg_weekly = total_commits / total_weeks
                avg_monthly = total_commits / total_months
            except ValueError:
                avg_daily = avg_weekly = avg_monthly = 0.0
        else:
            avg_daily = avg_weekly = avg_monthly = 0.0

        # 5. 组装结果
        metrics = {
            "repo_path": abs_path,
            "branch": branch,
            "total_commits": total_commits,
            "total_contributors": len(contributors),
            "first_commit_date": first_date,
            "last_commit_date": last_date,
            "active_days": active_days,
            "avg_daily_commits": round(avg_daily, 2),
            "avg_weekly_commits": round(avg_weekly, 2),
            "avg_monthly_commits": round(avg_monthly, 2),
            "total_insertions": insertions,
            "total_deletions": deletions,
            "total_files_changed": files_changed,
            "top_contributors": contributors[:5],
        }

        # 6. 格式化输出
        print_metrics_table(metrics)

        return metrics

    except RuntimeError as e:
        print_error(f"分析过程中出错: {e}")
        return None
