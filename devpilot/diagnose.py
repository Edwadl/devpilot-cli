"""
故障智能诊断模块

输入错误日志，利用 AI 大模型分析可能的故障原因和解决方案，
帮助开发者快速定位和解决问题。
"""

from pathlib import Path
from typing import Optional

from devpilot.ai_client import AIClient
from devpilot.config import ConfigManager
from devpilot.formatter import console, print_diagnose_result, print_error, print_info


# 故障诊断系统提示词
DIAGNOSE_SYSTEM_PROMPT = """你是一位资深的全栈工程师和运维专家，擅长故障排查和系统诊断。你具有丰富的调试经验，能够从错误日志中快速定位问题根因。

请对用户提供的错误日志进行智能诊断，按以下结构输出：

## 🔍 错误概要
简要概括错误的核心信息，用一两句话说清楚发生了什么。

## 🎯 根因分析
分析可能导致此错误的根本原因，按可能性从高到低排列：
- **原因 N**：描述
  - 可能性：🔴 高 / 🟡 中 / 🟢 低
  - 详细解释：为什么会这样

## 🛠️ 解决方案
针对每个可能的根因，给出具体的解决步骤：
### 方案 N：针对原因 N
1. 步骤一
2. 步骤二
3. ...
- 验证方法：如何确认问题已解决

## 🔄 临时规避方案
如果无法立即修复，提供临时规避方案，确保服务不中断。

## 📋 排查检查清单
给出一个结构化的排查步骤，方便开发者按顺序检查：
- [ ] 检查项1
- [ ] 检查项2
- [ ] ...

## 💡 预防建议
如何避免类似问题再次发生，包括：
- 代码层面的改进
- 监控和告警建议
- 配置优化建议

注意：
- 如果日志信息不足以判断，要明确指出需要哪些额外信息
- 解决方案要具体可操作，避免泛泛而谈
- 优先考虑最常见的故障模式"""


def read_error_log(text: str, file_path: Optional[str] = None) -> tuple[str, str]:
    """获取错误日志文本

    支持直接传入日志文本或从文件读取。

    Args:
        text: 直接传入的错误日志文本
        file_path: 错误日志文件路径（优先级高于 text）

    Returns:
        元组 (日志内容, 来源描述)
    """
    if file_path:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        content = path.read_text(encoding="utf-8")
        return content, f"文件: {file_path}"
    return text, "直接输入"


def run_diagnose(
    error_log: Optional[str] = None,
    file_path: Optional[str] = None,
) -> Optional[str]:
    """执行故障智能诊断

    输入错误日志文本或错误日志文件，调用 AI 进行智能诊断，
    输出根因分析和解决方案。

    Args:
        error_log: 错误日志文本
        file_path: 错误日志文件路径（与 error_log 二选一）

    Returns:
        诊断结果文本，失败时返回 None
    """
    # 1. 获取错误日志
    try:
        log_content, log_source = read_error_log(error_log or "", file_path)
    except FileNotFoundError as e:
        print_error(str(e))
        return None

    if not log_content.strip():
        print_error("错误日志为空，请提供日志文本或日志文件")
        return None

    # 2. 限制日志长度，避免超出 token 限制
    max_log_length = 8000
    if len(log_content) > max_log_length:
        log_content = log_content[:max_log_length] + "\n\n... (日志已截断，仅展示前 8000 字符)"
        print_info("日志较长，已截断至前 8000 字符进行分析")

    # 3. 调用 AI 进行诊断
    print_info("正在分析错误日志...")

    config = ConfigManager()
    if not config.is_configured():
        print_error("未配置 API Key，请先运行 `devpilot config --init`")
        return None

    client = AIClient(config)

    try:
        result = client.chat(
            messages=[
                {"role": "system", "content": DIAGNOSE_SYSTEM_PROMPT},
                {"role": "user", "content": f"请诊断以下错误日志：\n\n```\n{log_content}\n```"},
            ],
            temperature=0.3,  # 诊断需要较高的准确性
            max_tokens=4096,
        )
    except ValueError as e:
        print_error(str(e))
        return None
    except ConnectionError as e:
        print_error(str(e))
        return None

    # 4. 格式化输出
    print_diagnose_result(result, log_source)

    return result
