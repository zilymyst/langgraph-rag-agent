import json
import os
# 关闭mem0遥测，彻底消除posthog网络请求
os.environ["MEM0_TELEMETRY"] = "False"
# 禁用软链接警告
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
# 强制只读取本地缓存，绝不联网拉模型
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
# 关闭HF hub网络请求
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"
import uuid
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()
from typing import Any, Dict, List, Optional

try:
    from mem0 import Memory
except ImportError:
    Memory = None


class MemoryManager:
    def __init__(self, memory_file: str = "memory/memory.json"):
        self.memory_file = memory_file
        self._ensure_memory_file()
        self.mem0 = None
        self._init_mem0() 
    
    def _ensure_memory_file(self):
        """确保记忆文件所在目录存在，文件不存在则创建空列表"""
        folder = os.path.dirname(self.memory_file)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        if not os.path.exists(self.memory_file):
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=4)

    def _init_mem0(self):
        """初始化mem0（统一走OpenRouter+Qdrant）"""
        if Memory is None:
            print("⚠️ mem0 未安装，mem0 内存功能不可用")
            return
        
        print("🔍 开始初始化 mem0...")
        
        # 仅保留 OpenRouter 单套密钥校验
        openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        print(f"🔑 OPENROUTER_API_KEY: {'已设置' if openrouter_api_key else '未找到'}")  
        
        if not openrouter_api_key:
            print("⚠️ 未找到 OPENROUTER_API_KEY，mem0 未初始化")
            return
        print("✅ Key 检查通过")

        # 全局注入环境变量，解决base_url冲突
        os.environ["OPENAI_API_KEY"] = openrouter_api_key
        os.environ["OPENAI_BASE_URL"] = "https://openrouter.ai/api/v1"
            
        from qdrant_client import QdrantClient
        from qdrant_client.http.models import Distance, VectorParams

        try:
            client = QdrantClient(host="localhost", port=6333)
            print("✅ 已连接到 Qdrant")
            if not client.collection_exists("agent_memories"):
                client.create_collection(
                    collection_name="agent_memories",
                    vectors_config=VectorParams(size=1536, distance=Distance.COSINE)
                )
                print("✅ 已创建 1536 维 collection")
            else:
                print("ℹ️ collection 已存在")
        except Exception as e:
            print(f"⚠️ Qdrant 连接/创建失败: {e}")
            return

        config = {
            "vector_store": {
                "provider": "qdrant",
                "config": {
                    "host": "localhost",
                    "port": 6333,
                    "collection_name": "agent_memories",
                },
            },
            "llm": {
                "provider": "openai",
                "config": {
                    "model": "deepseek/deepseek-chat",
                    "api_key": openrouter_api_key
                }
            },
           "embedder": {
                "provider": "huggingface",
                "config": {
                    "model": "all-MiniLM-L6-v2",
                    "local_files_only": True
                }
            },
        }
                
        try:
            self.mem0 = Memory.from_config(config)
            print("✅ mem0 初始化成功 (统一走 OpenRouter 网关 + Qdrant 向量库)")
        except Exception as e:
            print(f"⚠️ mem0 初始化失败: {e}")
            self.mem0 = None

    def _normalize_memory(self, memory):
        """标准化记忆格式（兼容字符串/字典输入）"""
        if isinstance(memory, str):
            return {
                "id": str(uuid.uuid4()),
                "content": memory.strip(),  # 去除首尾空格
                "created_at": datetime.utcnow().isoformat() + "Z",
                "metadata": {},
            }

        if isinstance(memory, dict):
            normalized = {
                "id": memory.get("id", str(uuid.uuid4())),
                "content": memory.get("content", "").strip(),
                "created_at": memory.get(
                    "created_at", datetime.utcnow().isoformat() + "Z"
                ),
                "metadata": memory.get("metadata", {}),
            }
            return normalized

        return None

    def load_memories(self):
        """加载并标准化所有记忆"""
        try:
            with open(self.memory_file, "r", encoding="utf-8") as f:
                memories = json.load(f)
        except json.JSONDecodeError:
            print("⚠️ 记忆文件格式错误，重置为空列表")
            memories = []

        normalized = []
        for memory in memories:
            item = self._normalize_memory(memory)
            if item and item["content"]:  # 过滤空内容
                normalized.append(item)

        return normalized

    def save_memory(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """保存记忆（同时写入JSON文件和mem0向量库，避免重复）"""
        content = content.strip()
        if not content:
            print("⚠️ 记忆内容为空，跳过保存")
            return

        # 1. 检查JSON文件中是否已存在相同内容（忽略大小写+空格）
        memories = self.load_memories()
        content_lower = content.lower().replace(" ", "")
        for m in memories:
            if m["content"].lower().replace(" ", "") == content_lower:
                print(f"ℹ️ 记忆已存在，跳过保存：{content}")
                return

        # 2. 写入JSON文件
        memory = {
            "id": str(uuid.uuid4()),
            "content": content,
            "created_at": datetime.utcnow().isoformat() + "Z",
            "metadata": metadata or {},
        }
        memories.append(memory)

        with open(self.memory_file, "w", encoding="utf-8") as f:
            json.dump(memories, f, ensure_ascii=False, indent=4)
        print(f"✅ 已保存到JSON文件：{content}")

        # 3. 写入mem0向量库
        if self.mem0:
            try:
                result = self.mem0.add(content, user_id="default_user")
                print(f"✅ 已保存到mem0向量库：{content} | 结果：{result}")
            except Exception as e:
                print(f"⚠️ 保存到mem0失败：{e}")
        else:
            print("⚠️ mem0未初始化，仅保存到JSON文件")

    def list_memories(self, limit: Optional[int] = None, offset: int = 0) -> List[Dict[str, Any]]:
        """分页获取记忆"""
        memories = self.load_memories()
        if limit is None:
            return memories[offset:]
        return memories[offset : offset + limit]

    def get_memory(self, memory_id):
        """根据ID获取单条记忆"""
        for memory in self.load_memories():
            if memory["id"] == memory_id:
                return memory
        return None

    def delete_memory(self, memory_id):
        """根据ID删除记忆"""
        memories = self.load_memories()
        filtered = [m for m in memories if m["id"] != memory_id]
        if len(filtered) == len(memories):
            print(f"⚠️ 未找到要删除的记忆ID：{memory_id}")
            return False

        with open(self.memory_file, "w", encoding="utf-8") as f:
            json.dump(filtered, f, ensure_ascii=False, indent=4)
        print(f"✅ 已删除记忆ID：{memory_id}")
        return True

    def search_memory(self, keyword: str) -> List[Dict[str, Any]]:
        """搜索记忆（优先mem0语义检索，降级关键词匹配）"""
        keyword = keyword.strip()
        if not keyword:
            return []

        print(f"🔍 开始搜索记忆（关键词：{keyword}）")

        # 1. 优先用mem0语义检索
        if self.mem0:
            try:
                # 验证Qdrant连接
                from qdrant_client import QdrantClient
                client = QdrantClient(host="localhost", port=6333)
                if not client.collection_exists("agent_memories"):
                    print("⚠️ Qdrant collection不存在，降级关键词检索")
                    raise Exception("Collection not found")

                # 执行mem0搜索
                results = self.mem0.search(
                    keyword, 
                    user_id="default_user",
                    limit=10 # 限制返回数量
                   
                )
                print(f"📊 mem0原始搜索结果：{results}")

                # 兼容不同返回格式
                semantic_results = []
                if isinstance(results, dict):
                    results = results.get("results", [])
                for r in results:
                    if isinstance(r, dict):
                        content = r.get("memory") or r.get("content")
                        if content:
                            semantic_results.append({"content": content, "metadata": r.get("metadata", {})})
                if semantic_results:
                    print(f"✅ 语义检索找到 {len(semantic_results)} 条匹配")
                    return semantic_results
                else:
                    print("ℹ️ 语义检索未找到匹配，降级关键词检索")
            except Exception as e:
                print(f"⚠️ mem0搜索失败：{e}，降级关键词检索")

        # 2. 降级：关键词匹配（内容+metadata）
        memories = self.load_memories()
        keyword_lower = keyword.lower()
        keyword_results = []
        for m in memories:
            # 匹配内容
            if keyword_lower in m["content"].lower():
                keyword_results.append(m)
                continue
            # 匹配metadata
            for value in m["metadata"].values():
                if keyword_lower in str(value).lower():
                    keyword_results.append(m)
                    break
        print(f"✅ 关键词检索找到 {len(keyword_results)} 条匹配")
        return keyword_results

    def should_save_memory(self, text: str) -> bool:
        """判断文本是否值得保存为记忆"""
        keywords = [
            "喜欢", "兴趣", "目标", "计划", "准备", 
            "学校", "专业", "学习", "擅长", "讨厌",
            "习惯", "偏好", "梦想", "职业", "经历"
        ]
        return any(keyword in text for keyword in keywords)