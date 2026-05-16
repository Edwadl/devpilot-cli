# DevPilot CLI 示例输出

以下展示 DevPilot CLI 四个核心功能的输入→输出示例。

---

## 🔍 代码审查 (review)

**命令：**
```bash
devpilot review examples/sample_code.py
```

**输出示例：**

### 🎯 总体评价
评级：**待改进**。代码实现了基本的背包系统功能，但存在多处安全隐患、资源管理缺陷和逻辑漏洞，不建议直接用于生产环境。

### 🐛 潜在 Bug
- **位置**：`remove_item()` 方法
- **问题描述**：未检查 `slot_index` 是否在有效范围内，也未检查物品是否存在，直接访问 `self.items[slot_index]` 会抛出 `KeyError`
- **严重程度**：🔴 严重
- **修复建议**：
```python
def remove_item(self, slot_index: int, count: int = 1) -> bool:
    if slot_index not in self.items:
        return False
    item = self.items[slot_index]
    if item["count"] > count:
        item["count"] -= count
    else:
        del self.items[slot_index]
    self._remove_from_db(slot_index)
    return True
```

### 🔒 安全风险
- 硬编码数据库密码 `DB_PASSWORD = "game_admin_2024"`，应使用环境变量
- `export_to_json()` 未校验文件路径，存在路径遍历风险

### ⚡ 性能优化
- 全局 `db_connection` 未正确管理，每次创建实例都新建连接但不关闭旧连接
- `add_item()` 遍历所有槽位查找空位，时间复杂度 O(n)，应维护空闲槽位集合

---

## 📋 需求拆解 (decompose)

**命令：**
```bash
devpilot decompose -f examples/sample_requirement.txt
```

**输出示例：**

### 👤 用户故事
| 编号 | 用户故事 | 优先级 | 复杂度 |
|------|---------|--------|--------|
| US01 | 作为运营人员，我希望通过可视化界面配置限时活动，以便无需开发介入即可上线活动 | P0 | L |
| US02 | 作为运营人员，我希望使用预设模板创建活动，以便快速响应市场变化 | P1 | M |
| US03 | 作为产品经理，我希望对活动进行 A/B 测试，以便用数据驱动决策 | P1 | XL |
| US04 | 作为运营人员，我希望实时查看活动数据看板，以便及时调整策略 | P0 | M |
| US05 | 作为玩家，我希望活动到期自动结算，以便不遗漏奖励 | P0 | S |

### ✅ 验收标准（US01 示例）
- **Given** 运营人员已登录管理后台
- **When** 创建新的签到活动，设置起止时间、每日奖励和参与条件
- **Then** 活动保存后，在活动列表中可见，且配置参数与输入一致

---

## 🩺 故障诊断 (diagnose)

**命令：**
```bash
devpilot diagnose -f examples/sample_error.log
```

**输出示例：**

### 🔍 错误概要
玩家领取限时活动奖励时，背包系统查询活动分类失败，同时告警通知也因超时未发出。

### 🎯 根因分析
- **原因 1**：活动分类 `limited_event_2024_summer` 未注册到 `category_map` 中
  - 可能性：🔴 高
  - 可能是运营配置了新活动但未同步到背包系统的分类映射表

### 🛠️ 解决方案
1. 立即在 `category_map` 中添加缺失的活动分类映射
2. 修改 `get_items_by_category()` 使用 `.get()` 方法并设置默认值，避免 KeyError
3. 配置热更新机制，使活动分类变更无需重启服务

---

## 📊 效能度量 (metrics)

**命令：**
```bash
devpilot metrics .
```

**输出示例：**

### 🏗️ 仓库概览
| 指标 | 值 |
|------|-----|
| 总提交数 | 342 |
| 活跃贡献者 | 8 |
| 分析周期 | 2024-01-15 ~ 2024-06-15 |

### 📈 提交频率
| 指标 | 值 |
|------|-----|
| 日均提交 | 2.28 |
| 周均提交 | 15.93 |
| 提交活跃天数 | 128 |

### 👥 贡献者排行
| 排名 | 贡献者 | 提交数 | 占比 |
|------|--------|--------|------|
| 1 | edward | 128 | 37.4% |
| 2 | alice | 86 | 25.1% |
| 3 | bob | 52 | 15.2% |
