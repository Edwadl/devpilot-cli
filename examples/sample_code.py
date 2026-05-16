"""
游戏背包系统模块 - 示例代码（用于 devpilot review 演示）

这是一个包含多种典型问题的游戏背包系统实现，
用于演示 DevPilot CLI 的 AI 代码审查功能。
"""

import json
import sqlite3
from typing import List, Dict, Optional


# 硬编码的数据库密钥（安全问题）
DB_PASSWORD = "game_admin_2024"

# 全局数据库连接（资源管理问题）
db_connection = None


class Item:
    """游戏物品"""

    def __init__(self, item_id: int, name: str, item_type: str, rarity: str, stackable: bool = True):
        self.item_id = item_id
        self.name = name
        self.item_type = item_type
        self.rarity = rarity
        self.stackable = stackable


class BackpackSystem:
    """游戏背包系统

    管理玩家的物品背包，支持添加、删除、查询和整理物品。
    """

    MAX_SLOTS = 100

    def __init__(self, player_id: str, capacity: int = 20):
        self.player_id = player_id
        self.capacity = capacity
        self.items: Dict[int, Dict] = {}  # slot_index -> item_data
        self._init_db()

    def _init_db(self):
        """初始化数据库连接"""
        global db_connection
        # 每次创建实例都会创建新连接，未关闭旧连接
        db_connection = sqlite3.connect(f"backpack_{self.player_id}.db")
        cursor = db_connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS items (
                slot_index INTEGER PRIMARY KEY,
                item_id INTEGER,
                name TEXT,
                count INTEGER DEFAULT 1
            )
        """)
        db_connection.commit()

    def add_item(self, item: Item, count: int = 1) -> bool:
        """添加物品到背包

        Args:
            item: 物品对象
            count: 数量

        Returns:
            是否添加成功
        """
        # 没有检查背包容量
        # 没有处理可堆叠物品的合并逻辑
        for i in range(self.capacity):
            if i not in self.items:
                self.items[i] = {
                    "item_id": item.item_id,
                    "name": item.name,
                    "type": item.item_type,
                    "rarity": item.rarity,
                    "count": count,
                }
                self._save_to_db(i, self.items[i])
                return True
        return False

    def remove_item(self, slot_index: int, count: int = 1) -> bool:
        """从背包移除物品

        Args:
            slot_index: 背包槽位索引
            count: 移除数量

        Returns:
            是否移除成功
        """
        # 没有检查 slot_index 是否在有效范围内
        # 没有检查物品是否存在
        item = self.items[slot_index]
        if item["count"] > count:
            item["count"] -= count
        else:
            del self.items[slot_index]
        self._remove_from_db(slot_index)
        return True

    def get_item(self, slot_index: int) -> Optional[Dict]:
        """获取指定槽位的物品

        Args:
            slot_index: 背包槽位索引

        Returns:
            物品数据字典，不存在时返回 None
        """
        return self.items.get(slot_index)

    def find_items_by_type(self, item_type: str) -> List[Dict]:
        """按类型查找物品

        Args:
            item_type: 物品类型

        Returns:
            匹配的物品列表
        """
        results = []
        for slot, item in self.items.items():
            if item["type"] == item_type:
                results.append(item)
        return results

    def sort_by_rarity(self) -> None:
        """按稀有度排序背包物品"""
        rarity_order = {"legendary": 0, "epic": 1, "rare": 2, "uncommon": 3, "common": 4}

        # 排序后丢失了原有的 slot_index 信息
        sorted_items = sorted(
            self.items.values(),
            key=lambda x: rarity_order.get(x["rarity"], 99)
        )

        self.items = {}
        for i, item in enumerate(sorted_items):
            self.items[i] = item

    def _save_to_db(self, slot_index: int, item_data: Dict):
        """保存物品到数据库"""
        global db_connection
        cursor = db_connection.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO items VALUES (?, ?, ?, ?)",
            (slot_index, item_data["item_id"], item_data["name"], item_data["count"])
        )
        db_connection.commit()

    def _remove_from_db(self, slot_index: int):
        """从数据库删除物品"""
        global db_connection
        cursor = db_connection.cursor()
        cursor.execute("DELETE FROM items WHERE slot_index = ?", (slot_index,))
        db_connection.commit()

    def export_to_json(self, filepath: str) -> None:
        """导出背包数据为 JSON 文件

        Args:
            filepath: 导出文件路径
        """
        # 文件路径没有做安全校验，可能存在路径遍历风险
        with open(filepath, "w") as f:
            json.dump(self.items, f)

    def __str__(self):
        return f"Backpack(player={self.player_id}, items={len(self.items)}/{self.capacity})"


# 使用示例
if __name__ == "__main__":
    backpack = BackpackSystem("player_001", capacity=30)

    # 添加一些游戏物品
    sword = Item(1001, "破晓之剑", "weapon", "legendary", stackable=False)
    potion = Item(2001, "生命药水", "consumable", "common", stackable=True)

    backpack.add_item(sword)
    backpack.add_item(potion, count=10)

    print(backpack)
    print("武器类物品:", backpack.find_items_by_type("weapon"))
