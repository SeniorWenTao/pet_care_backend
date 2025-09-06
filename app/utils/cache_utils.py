# utils/cache_utils.py
"""
缓存工具类
提供Redis缓存的统一访问接口
"""

import json
import pickle
from typing import Any, Optional, Union, List
import logging
from datetime import timedelta

from app.core.config import settings

logger = logging.getLogger(__name__)


class CacheManager:
    """
    缓存管理类
    提供统一的缓存访问接口
    """

    def __init__(self, redis_client=None):
        """
        初始化缓存管理器

        Args:
            redis_client: Redis客户端实例（如果为None，则自动创建）
        """
        self.redis_client = redis_client

    def _get_redis(self):
        """
        获取Redis客户端
        """
        if self.redis_client is None:
            import redis
            self.redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                decode_responses=False  # 不自动解码，以便处理多种数据类型
            )
        return self.redis_client

    def get(self, key: str, default: Any = None) -> Any:
        """
        获取缓存值

        Args:
            key: 缓存键
            default: 默认值

        Returns:
            缓存值或默认值
        """
        try:
            redis_client = self._get_redis()
            value = redis_client.get(key)

            if value is None:
                return default

            # 尝试解析为JSON
            try:
                return json.loads(value.decode('utf-8'))
            except (json.JSONDecodeError, UnicodeDecodeError):
                # 如果不是JSON，尝试反序列化
                try:
                    return pickle.loads(value)
                except pickle.UnpicklingError:
                    # 如果都不是，返回原始字节
                    return value.decode('utf-8')

        except Exception as e:
            logger.error(f"获取缓存失败: {key}, 错误: {str(e)}")
            return default

    def set(self, key: str, value: Any, expire: Optional[int] = None) -> bool:
        """
        设置缓存值

        Args:
            key: 缓存键
            value: 缓存值
            expire: 过期时间（秒）

        Returns:
            是否设置成功
        """
        try:
            redis_client = self._get_redis()

            # 尝试序列化为JSON
            try:
                serialized_value = json.dumps(value).encode('utf-8')
            except (TypeError, OverflowError):
                # 如果无法序列化为JSON，使用pickle
                try:
                    serialized_value = pickle.dumps(value)
                except pickle.PicklingError:
                    # 如果都无法序列化，转换为字符串
                    serialized_value = str(value).encode('utf-8')

            if expire is not None:
                return redis_client.setex(key, expire, serialized_value)
            else:
                return redis_client.set(key, serialized_value)

        except Exception as e:
            logger.error(f"设置缓存失败: {key}, 错误: {str(e)}")
            return False

    def delete(self, key: str) -> bool:
        """
        删除缓存值

        Args:
            key: 缓存键

        Returns:
            是否删除成功
        """
        try:
            redis_client = self._get_redis()
            return redis_client.delete(key) > 0
        except Exception as e:
            logger.error(f"删除缓存失败: {key}, 错误: {str(e)}")
            return False

    def exists(self, key: str) -> bool:
        """
        检查缓存键是否存在

        Args:
            key: 缓存键

        Returns:
            是否存在
        """
        try:
            redis_client = self._get_redis()
            return redis_client.exists(key) > 0
        except Exception as e:
            logger.error(f"检查缓存存在失败: {key}, 错误: {str(e)}")
            return False

    def expire(self, key: str, expire: int) -> bool:
        """
        设置缓存过期时间

        Args:
            key: 缓存键
            expire: 过期时间（秒）

        Returns:
            是否设置成功
        """
        try:
            redis_client = self._get_redis()
            return redis_client.expire(key, expire)
        except Exception as e:
            logger.error(f"设置缓存过期失败: {key}, 错误: {str(e)}")
            return False

    def incr(self, key: str, amount: int = 1) -> Optional[int]:
        """
        增加缓存值（原子操作）

        Args:
            key: 缓存键
            amount: 增加量

        Returns:
            增加后的值，如果失败返回None
        """
        try:
            redis_client = self._get_redis()
            return redis_client.incrby(key, amount)
        except Exception as e:
            logger.error(f"增加缓存值失败: {key}, 错误: {str(e)}")
            return None

    def decr(self, key: str, amount: int = 1) -> Optional[int]:
        """
        减少缓存值（原子操作）

        Args:
            key: 缓存键
            amount: 减少量

        Returns:
            减少后的值，如果失败返回None
        """
        try:
            redis_client = self._get_redis()
            return redis_client.decrby(key, amount)
        except Exception as e:
            logger.error(f"减少缓存值失败: {key}, 错误: {str(e)}")
            return None

    def keys(self, pattern: str = "*") -> List[str]:
        """
        获取匹配模式的缓存键

        Args:
            pattern: 键模式

        Returns:
            匹配的键列表
        """
        try:
            redis_client = self._get_redis()
            return [key.decode('utf-8') for key in redis_client.keys(pattern)]
        except Exception as e:
            logger.error(f"获取缓存键失败: {pattern}, 错误: {str(e)}")
            return []

    def hget(self, key: str, field: str, default: Any = None) -> Any:
        """
        获取哈希表中的字段值

        Args:
            key: 哈希表键
            field: 字段名
            default: 默认值

        Returns:
            字段值或默认值
        """
        try:
            redis_client = self._get_redis()
            value = redis_client.hget(key, field)

            if value is None:
                return default

            # 尝试解析为JSON
            try:
                return json.loads(value.decode('utf-8'))
            except (json.JSONDecodeError, UnicodeDecodeError):
                # 如果不是JSON，尝试反序列化
                try:
                    return pickle.loads(value)
                except pickle.UnpicklingError:
                    # 如果都不是，返回原始字节
                    return value.decode('utf-8')

        except Exception as e:
            logger.error(f"获取哈希字段失败: {key}:{field}, 错误: {str(e)}")
            return default

    def hset(self, key: str, field: str, value: Any) -> bool:
        """
        设置哈希表中的字段值

        Args:
            key: 哈希表键
            field: 字段名
            value: 字段值

        Returns:
            是否设置成功
        """
        try:
            redis_client = self._get_redis()

            # 尝试序列化为JSON
            try:
                serialized_value = json.dumps(value).encode('utf-8')
            except (TypeError, OverflowError):
                # 如果无法序列化为JSON，使用pickle
                try:
                    serialized_value = pickle.dumps(value)
                except pickle.PicklingError:
                    # 如果都无法序列化，转换为字符串
                    serialized_value = str(value).encode('utf-8')

            return redis_client.hset(key, field, serialized_value) >= 0

        except Exception as e:
            logger.error(f"设置哈希字段失败: {key}:{field}, 错误: {str(e)}")
            return False

    def hdel(self, key: str, field: str) -> bool:
        """
        删除哈希表中的字段

        Args:
            key: 哈希表键
            field: 字段名

        Returns:
            是否删除成功
        """
        try:
            redis_client = self._get_redis()
            return redis_client.hdel(key, field) > 0
        except Exception as e:
            logger.error(f"删除哈希字段失败: {key}:{field}, 错误: {str(e)}")
            return False

    def get_or_set(self, key: str, default_func, expire: Optional[int] = None) -> Any:
        """
        获取缓存值，如果不存在则设置默认值

        Args:
            key: 缓存键
            default_func: 默认值生成函数
            expire: 过期时间（秒）

        Returns:
            缓存值
        """
        value = self.get(key)
        if value is not None:
            return value

        value = default_func()
        self.set(key, value, expire)
        return value