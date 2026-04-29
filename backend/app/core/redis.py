"""
Redis模块 - 异步Redis客户端
"""

from typing import Optional

import redis.asyncio as redis
from redis.asyncio import Redis

from app.core.config import settings
from app.core.logging import logger


# 全局Redis客户端
redis_client: Optional[Redis] = None


async def init_redis():
    """初始化Redis连接"""
    global redis_client
    try:
        redis_client = redis.from_url(
            settings.REDIS_URL,
            password=settings.REDIS_PASSWORD or None,
            encoding="utf-8",
            decode_responses=True,
        )
        await redis_client.ping()
        logger.info("Redis connection successful")
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")
        redis_client = None


async def close_redis():
    """关闭Redis连接"""
    global redis_client
    if redis_client:
        await redis_client.close()
        logger.info("Redis connection closed")


def get_redis() -> Redis:
    """获取Redis客户端"""
    if redis_client is None:
        raise RuntimeError("Redis client not initialized")
    return redis_client