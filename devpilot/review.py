"""
代码审查模块

读取代码文件，利用 AI 大模型进行智能代码审查，
输出优化建议、潜在 Bug 和安全风险分析。
"""

from pathlib import Path
from typing import Optional

from devpilot.ai_client import AIClient
from devpilot.config import ConfigManager
from devpilot.formatter import console, print_review_result, print_error, print_info


# 代码审查系统提示词——精心设计的 Prompt Engineering
REVIEW_SYSTEM_PROMPT = """你是一位资深的代码审查专家，擅长多种编程语言和框架。你的审查风格严谨但友好，既能发现深层次的问题，也能给出可操作的改进建议。

请对用户提交的代码进行全方位审查，按以下结构输出：

## 🎯 总体评价
简要总结代码质量，给出评级（优秀/良好/一般/待改进）和核心理由。

## 🐛 潜在 Bug
列出代码中可能存在的 Bug 或逻辑错误。每个问题包含：
- **位置**：具体行号或代码片段
- **问题描述**：什么情况下会出问题
- **严重程度**：🔴 严重 / 🟡 中等 / 🟢 轻微
- **修复建议**：给出修正后的代码片段

## 🔒 安全风险
检查是否存在安全隐患，包括但不限于：
- 注入攻击（SQL 注入、命令注入、XSS 等）
- 敏感信息泄露（硬编码密钥、日志输出敏感数据等）
- 权限控制缺陷
- 不安全的依赖使用

## ⚡ 性能优化
识别性能瓶颈和可优化的点，例如：
- 不必要的循环或重复计算
- 资源泄漏（未关闭的连接、文件等）
- 可以使用更高效的数据结构或算法

## 🧹 代码风格与可维护性
从代码整洁度角度提出建议：
- 命名规范
- 函数/方法长度和职责
- 注释和文档完整性
- 错误处理策略

## 💡 改进建议
给出你认为最有价值的 2-3 个改进方向，按优先级排列。

注意：
- 如果代码质量很好，不要为了找问题而找问题，可以适当赞赏
- 修复建议要给出具体的代码片段，不要只说"应该修改"
- 审查标准要符合业界最佳实践"""


REVIEW_USER_TEMPLATE = """请审查以下代码文件：

文件名：{file_name}
编程语言：{language}

```{language}
{code}
```

请给出详细的代码审查报告。"""


# 常见编程语言的文件扩展名映射
LANGUAGE_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".java": "java",
    ".go": "go",
    ".rs": "rust",
    ".cpp": "cpp",
    ".c": "c",
    ".cs": "csharp",
    ".rb": "ruby",
    ".php": "php",
    ".swift": "swift",
    ".kt": "kotlin",
    ".scala": "scala",
    ".sh": "bash",
    ".sql": "sql",
    ".html": "html",
    ".css": "css",
    ".vue": "vue",
    ".jsx": "jsx",
    ".tsx": "tsx",
    ".lua": "lua",
    ".gd": "gdscript",
}


def detect_language(file_path: str) -> str:
    """根据文件扩展名检测编程语言

    Args:
        file_path: 文件路径

    Returns:
        编程语言名称，未知时返回 "text"
    """
    suffix = Path(file_path).suffix.lower()
    return LANGUAGE_MAP.get(suffix, "text")


def read_code_file(file_path: str) -> str:
    """读取代码文件内容

    Args:
        file_path: 文件路径

    Returns:
        文件内容字符串

    Raises:
        FileNotFoundError: 文件不存在
        IOError: 文件读取失败
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"文件不存在: {file_path}")
    if not path.is_file():
        raise IOError(f"路径不是文件: {file_path}")
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        # 尝试其他常见编码
        try:
            return path.read_text(encoding="gbk")
        except UnicodeDecodeError:
            raise IOError(f"无法解码文件: {file_path}，请确保文件为文本格式")


def run_review(file_path: str, stream: bool = False) -> Optional[str]:
    """执行代码审查

    读取指定文件，调用 AI 进行智能代码审查，并格式化输出结果。

    Args:
        file_path: 待审查的代码文件路径
        stream: 是否流式输出（暂未启用，预留接口）

    Returns:
        审查结果文本，失败时返回 None
    """
    # 1. 读取代码文件
    try:
        code = read_code_file(file_path)
    except FileNotFoundError as e:
        print_error(str(e))
        return None
    except IOError as e:
        print_error(str(e))
        return None

    if not code.strip():
        print_error("文件内容为空，无需审查")
        return None

    # 2. 检测编程语言
    language = detect_language(file_path)
    file_name = Path(file_path).name

    # 3. 构造提示词
    user_message = REVIEW_USER_TEMPLATE.format(
        file_name=file_name,
        language=language,
        code=code,
    )

    # 4. 调用 AI 进行审查
    print_info(f"正在审查 [bold]{file_name}[/bold] (语言: {language})...")

    config = ConfigManager()
    if not config.is_configured():
        print_error("未配置 API Key，请先运行 `devpilot config --init`")
        return None

    client = AIClient(config)

    try:
        result = client.chat(
            messages=[
                {"role": "system", "content": REVIEW_SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            temperature=0.3,  # 审查需要较低的创造性
        )
    except ValueError as e:
        print_error(str(e))
        return None
    except ConnectionError as e:
        print_error(str(e))
        return None

    # 5. 格式化输出
    print_review_result(result, file_path)

    return result
