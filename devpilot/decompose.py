"""
需求智能拆解模块

输入需求描述，利用 AI 大模型将模糊的需求拆解为
结构化的用户故事、功能点和验收标准。
"""

from typing import Optional

from devpilot.ai_client import AIClient
from devpilot.config import ConfigManager
from devpilot.formatter import console, print_decompose_result, print_error, print_info


# 需求拆解系统提示词
DECOMPOSE_SYSTEM_PROMPT = """你是一位经验丰富的产品经理，擅长需求分析和项目拆解。你的能力是将模糊、高层次的需求描述，转化为开发团队可以直接执行的结构化任务。

请对用户输入的需求进行智能拆解，按以下结构输出：

## 📌 需求理解
用自己的话复述需求，确认理解是否正确。如有模糊之处，指出需要进一步澄清的点。

## 👤 用户故事
按角色拆分为多个用户故事，格式：
- **作为** [角色]，**我希望** [功能]，**以便** [价值]
- 每个用户故事标注优先级（P0/P1/P2）和复杂度（S/M/L/XL）

## 🧩 功能点清单
将每个用户故事细化为具体功能点，格式：
| 编号 | 功能点 | 描述 | 优先级 | 预估工作量 |
|------|--------|------|--------|-----------|
| F01  | ...    | ...  | P0     | 2d        |

## ✅ 验收标准
为每个核心功能点定义可测试的验收标准（Given-When-Then 格式）：
- **Given** 前置条件
- **When** 操作行为
- **Then** 期望结果

## 🏗️ 技术建议（可选）
如果需求涉及明显的技术选型或架构决策，给出简要建议。

## ⚠️ 风险与依赖
识别可能的风险点和外部依赖。

注意：
- 拆解粒度要适中，每个功能点应该可以在1-3天内完成
- 验收标准要具体可测量，避免模糊描述
- 考虑边界情况和异常流程"""


def read_requirement(text: str, file_path: Optional[str] = None) -> str:
    """获取需求文本

    支持直接传入文本或从文件读取。

    Args:
        text: 直接传入的需求文本
        file_path: 需求文件路径（优先级高于 text）

    Returns:
        需求文本内容
    """
    if file_path:
        from pathlib import Path
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        return path.read_text(encoding="utf-8")
    return text


def run_decompose(
    requirement: Optional[str] = None,
    file_path: Optional[str] = None,
) -> Optional[str]:
    """执行需求智能拆解

    输入需求描述或需求文件，调用 AI 进行结构化拆解，
    输出用户故事、功能点和验收标准。

    Args:
        requirement: 需求描述文本
        file_path: 需求文件路径（与 requirement 二选一）

    Returns:
        拆解结果文本，失败时返回 None
    """
    # 1. 获取需求文本
    try:
        req_text = read_requirement(requirement or "", file_path)
    except FileNotFoundError as e:
        print_error(str(e))
        return None

    if not req_text.strip():
        print_error("需求描述为空，请提供需求文本或需求文件")
        return None

    # 2. 调用 AI 进行拆解
    print_info("正在拆解需求...")

    config = ConfigManager()
    if not config.is_configured():
        print_error("未配置 API Key，请先运行 `devpilot config --init`")
        return None

    client = AIClient(config)

    try:
        result = client.chat(
            messages=[
                {"role": "system", "content": DECOMPOSE_SYSTEM_PROMPT},
                {"role": "user", "content": f"请拆解以下需求：\n\n{req_text}"},
            ],
            temperature=0.5,  # 需要一定的创造性但保持结构化
        )
    except ValueError as e:
        print_error(str(e))
        return None
    except ConnectionError as e:
        print_error(str(e))
        return None

    # 3. 格式化输出
    print_decompose_result(result, req_text)

    return result
