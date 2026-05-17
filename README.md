<div align="center">

# ✈️ DevPilot CLI

**AI 驱动的研发效能命令行工具**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg)](docs/CONTRIBUTING.md)

*源自平台工程思维，让 AI 成为开发者的副驾驶*

</div>

---

## 🎯 为什么做这个工具？

在平台工程（Platform Engineering）理念中，**开发者自助服务（Developer Self-Service）** 是核心原则——开发者应该能自主完成日常研发任务，而不是等待平台团队排期。

然而现实中：
- 🔍 代码审查依赖资深工程师的时间，排队等待成为瓶颈
- 📋 需求拆解依赖产品经理的经验，质量参差不齐
- 🩺 故障排查依赖运维的排班，深夜告警无人响应
- 📊 效能度量依赖数据平台，小团队难以建设

**DevPilot CLI** 的设计理念：**将 AI 能力下沉到开发者终端**，让每一位开发者都拥有一个随时可用的"副驾驶"，无需等待、无需排期、无需平台建设。

> 💡 这是一个**轻量入口**，而非完整平台——但它的设计遵循平台工程的"黄金路径"思想，未来可平滑演进为完整的研发效能平台。

---

## ✨ 功能特性

| 命令 | 功能 | 说明 |
|------|------|------|
| `devpilot review <file>` | 🔍 **AI 代码审查** | 读取代码文件，给出优化建议、潜在 Bug、安全风险分析 |
| `devpilot decompose <text>` | 📋 **需求智能拆解** | 输入需求描述，输出用户故事、功能点、验收标准 |
| `devpilot diagnose <error_log>` | 🩺 **故障智能诊断** | 输入错误日志，AI 分析根因和解决方案 |
| `devpilot metrics <repo_path>` | 📊 **效能度量分析** | 分析 Git 仓库，输出提交频率、代码变更量、贡献者统计 |
| `devpilot config` | ⚙️ **配置管理** | 设置 API Key、模型选择、Base URL 等 |

---

## 🚀 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/Edwadl/devpilot-cli.git
cd devpilot-cli

# 安装依赖
pip install -r requirements.txt

# 开发模式安装（推荐，修改代码后立即生效）
pip install -e .
```

安装完成后即可使用 `devpilot` 命令：

```bash
devpilot --version
# devpilot 0.1.0
```

### 配置

```bash
# 交互式初始化（推荐首次使用）
devpilot config --init

# 或单独设置各配置项
devpilot config --api-key sk-your-api-key
devpilot config --base-url https://api.deepseek.com/v1   # 使用 DeepSeek
devpilot config --model deepseek-chat                      # 设置模型

# 也可以通过环境变量配置
export DEVPILOT_API_KEY=sk-your-api-key
export DEVPILOT_BASE_URL=https://api.deepseek.com/v1
export DEVPILOT_MODEL=deepseek-chat
```

> 🌐 **支持所有 OpenAI 兼容 API**：DeepSeek、Moonshot、GLM、Ollama 本地模型等，只需配置 `base_url` 即可切换。

### 使用示例

```bash
# 代码审查
devpilot review src/main.py

# 需求拆解
devpilot decompose "实现游戏背包系统，支持物品添加、删除和排序"
devpilot decompose -f requirement.txt

# 故障诊断
devpilot diagnose "KeyError: 'limited_event_2024_summer'"
devpilot diagnose -f error.log

# 效能度量
devpilot metrics .
devpilot metrics /path/to/repo
```

---

## 📸 示例展示

### 🔍 代码审查

```bash
$ devpilot review examples/sample_code.py
```

```
╭──────────────────────────────────────────────────╮
│        🔍 代码审查报告                            │
╰──────────────────────────────────────────────────╯
📄 文件: sample_code.py
──────────────────────────────────────────────────────

## 🎯 总体评价
评级：**待改进**。代码实现了基本的背包系统功能，但存在多处
安全隐患、资源管理缺陷和逻辑漏洞。

## 🐛 潜在 Bug
- **位置**：`remove_item()` 方法
- **问题描述**：未检查 slot_index 是否在有效范围内，直接访问
  会抛出 KeyError
- **严重程度**：🔴 严重
- **修复建议**：添加边界检查和存在性校验

## 🔒 安全风险
- 硬编码数据库密码 `DB_PASSWORD = "game_admin_2024"`
- `export_to_json()` 未校验文件路径，存在路径遍历风险

## ⚡ 性能优化
- 全局 db_connection 未正确管理，每次新建连接不关闭旧连接
- `add_item()` 遍历所有槽位，应维护空闲槽位集合
```

### 📋 需求拆解

```bash
$ devpilot decompose -f examples/sample_requirement.txt
```

```
╭──────────────────────────────────────────────────╮
│        📋 需求智能拆解报告                        │
╰──────────────────────────────────────────────────╯
📝 原始需求: 游戏活动运营平台 - 限时活动配置系统...
──────────────────────────────────────────────────────

## 👤 用户故事

| 编号 | 用户故事 | 优先级 | 复杂度 |
|------|---------|--------|--------|
| US01 | 作为运营人员，我希望通过可视化界面配置限时活动... | P0 | L |
| US02 | 作为运营人员，我希望使用预设模板创建活动... | P1 | M |
| US03 | 作为产品经理，我希望对活动进行A/B测试... | P1 | XL |

## ✅ 验收标准（US01）

- **Given** 运营人员已登录管理后台
- **When** 创建新的签到活动，设置起止时间和奖励规则
- **Then** 活动保存后在列表中可见，配置参数与输入一致
```

### 🩺 故障诊断

```bash
$ devpilot diagnose -f examples/sample_error.log
```

```
╭──────────────────────────────────────────────────╮
│        🩺 故障智能诊断报告                        │
╰──────────────────────────────────────────────────╯
📋 日志来源: 文件: examples/sample_error.log
──────────────────────────────────────────────────────

## 🔍 错误概要
玩家领取限时活动奖励时，背包系统查询活动分类失败（KeyError），
同时告警通知也因超时未发出。

## 🎯 根因分析

- **原因 1**：活动分类 `limited_event_2024_summer` 未注册到
  category_map 中（🔴 高可能性）
  → 运营配置了新活动但未同步到背包系统

## 🛠️ 解决方案

1. 立即在 category_map 中添加缺失的活动分类映射
2. 修改 get_items_by_category() 使用 .get() 方法设置默认值
3. 配置热更新机制，活动分类变更无需重启服务
```

### 📊 效能度量

```bash
$ devpilot metrics .
```

```
╭──────────────────────────────────────────────────╮
│        📊 研发效能度量报告                        │
╰──────────────────────────────────────────────────╯

        🏗️ 仓库概览
┌────────────────┬──────────────────────┐
│ 指标           │ 值                   │
├────────────────┼──────────────────────┤
│ 总提交数       │ 342                  │
│ 活跃贡献者     │ 8                    │
│ 分析周期       │ 2024-01-15 ~ 06-15  │
└────────────────┴──────────────────────┘

        📈 提交频率
┌────────────────┬──────────────────────┐
│ 日均提交       │ 2.28                 │
│ 周均提交       │ 15.93                │
│ 提交活跃天数   │ 128                  │
└────────────────┴──────────────────────┘

        👥 贡献者排行 (Top 5)
┌──────┬────────────┬────────┬────────┐
│ 排名 │ 贡献者     │ 提交数 │ 占比   │
├──────┼────────────┼────────┼────────┤
│  1   │ edward     │ 128    │ 37.4%  │
│  2   │ alice      │ 86     │ 25.1%  │
│  3   │ bob        │ 52     │ 15.2%  │
└──────┴────────────┴────────┴────────┘
```

---

## 🏗️ 技术架构

```
┌─────────────────────────────────────────────────────┐
│                    DevPilot CLI                      │
│                   (Click 框架)                       │
├─────────┬───────────┬───────────┬──────────┬────────┤
│ review  │ decompose │ diagnose  │ metrics  │ config │
│ 代码审查 │ 需求拆解  │ 故障诊断   │ 效能度量  │ 配置管理│
├─────────┴───────────┴───────────┼──────────┴────────┤
│              AI Client          │    Git Analysis    │
│     (OpenAI / 兼容 API)        │   (subprocess)     │
├─────────────────────────────────┼───────────────────┤
│          Formatter (Rich)       │  Config Manager   │
│         终端美化输出             │  ~/.devpilot/     │
└─────────────────────────────────┴───────────────────┘
```

**核心设计决策：**
- **AI Client 统一调用层**：所有 AI 能力通过 `ai_client.py` 统一调用，支持 OpenAI 和任意兼容 API，通过 `base_url` 配置切换
- **Prompt Engineering**：每个功能模块精心设计了系统提示词，确保 AI 输出结构化、可操作的结果
- **零额外依赖的 metrics**：通过 `subprocess` 调用 `git` 命令分析仓库数据，无需安装 GitPython 等库
- **配置优先级**：环境变量 > 配置文件 > 默认值，灵活适配各种部署场景

---

## 🔄 与平台工程的关系

DevPilot CLI 不是一个完整的研发效能平台，而是**平台工程的轻量入口**：

```
完整研发效能平台                          DevPilot CLI（当前）
┌─────────────────────┐               ┌───────────────────┐
│  Web UI / Dashboard │               │  Terminal / CLI    │
├─────────────────────┤               ├───────────────────┤
│  团队协作 & 权限    │    ──演进──>   │  个人自助使用      │
│  数据看板 & 趋势    │               │  单次命令输出      │
│  CI/CD 集成        │               │  手动触发          │
│  多项目聚合分析     │               │  单仓库分析        │
├─────────────────────┤               ├───────────────────┤
│  微服务 + 数据库    │               │  单进程 + AI API   │
└─────────────────────┘               └───────────────────┘
```

**设计遵循平台工程三大原则：**
1. **开发者自助**：开发者自主运行命令获取结果，无需等待他人
2. **黄金路径**：提供经过验证的最佳实践 Prompt，降低使用门槛
3. **渐进式演进**：从 CLI 起步，逐步演进为完整的平台服务

---

## 🗺️ Roadmap

### v0.2 - 增强体验
- [ ] 流式输出支持（实时显示 AI 生成内容）
- [ ] 支持多文件批量审查
- [ ] 审查结果导出为 Markdown / HTML
- [ ] 自定义 Prompt 模板

### v0.3 - 团队协作
- [ ] 团队配置共享（.devpilot.yml 项目级配置）
- [ ] 审查结果上传至共享存储
- [ ] PR 集成（GitHub Action / GitLab CI）
- [ ] 效能数据对比与趋势分析

### v0.4 - 平台化
- [ ] Web UI 看板（Flask / FastAPI）
- [ ] 数据持久化与团队聚合分析
- [ ] 效能度量 DORA 指标支持
- [ ] Slack / 飞书通知集成

### v1.0 - 企业级
- [ ] 私有化部署方案
- [ ] 多模型路由与降级策略
- [ ] RBAC 权限管理
- [ ] 审计日志

---

## 🛠️ 技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| CLI 框架 | [Click](https://click.palletsprojects.com/) | Python 生态最成熟的命令行框架 |
| AI 调用 | [httpx](https://www.python-httpx.org/) | 异步友好的 HTTP 客户端，兼容 OpenAI API |
| 终端美化 | [Rich](https://rich.readthedocs.io/) | 终端富文本渲染，表格/Markdown/进度条 |
| 数据分析 | Git CLI (subprocess) | 零依赖调用 git 命令分析仓库数据 |
| 配置管理 | JSON + 环境变量 | 灵活的配置方案，支持多种部署场景 |

---

## 📄 许可证

[MIT License](LICENSE) © 2024 Edward

---

<div align="center">

**如果这个项目对你有帮助，请给个 ⭐️ Star！**

Made with ❤️ by Edward · 物联网工程 · 热爱平台工程与 AI

</div>
