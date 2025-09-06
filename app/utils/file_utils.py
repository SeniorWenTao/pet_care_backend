# utils/file_utils.py
"""
文件处理工具函数
处理文件上传、下载和管理的工具函数
"""

import os
import uuid
import shutil
from typing import Optional, Tuple
from fastapi import UploadFile, HTTPException
from fastapi import status
import magic
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


def save_uploaded_file(upload_file: UploadFile, sub_directory: str = "", allowed_types: list = None) -> str:
    """
    保存上传的文件

    Args:
        upload_file: 上传的文件对象
        sub_directory: 子目录
        allowed_types: 允许的文件类型

    Returns:
        保存后的文件路径

    Raises:
        HTTPException: 如果文件类型不允许或保存失败
    """
    if allowed_types is None:
        allowed_types = ["image/jpeg", "image/png", "image/gif"]

    # 验证文件类型
    validate_image_file(upload_file, allowed_types)

    try:
        # 创建目录
        upload_dir = os.path.join(settings.FILE_STORAGE_PATH, sub_directory)
        os.makedirs(upload_dir, exist_ok=True)

        # 生成唯一文件名
        file_extension = os.path.splitext(upload_file.filename)[1]
        unique_filename = f"{uuid.uuid4().hex}{file_extension}"
        file_path = os.path.join(upload_dir, unique_filename)

        # 保存文件
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)

        # 返回相对路径
        relative_path = os.path.join(sub_directory, unique_filename)
        return relative_path

    except Exception as e:
        logger.error(f"保存文件失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文件保存失败: {str(e)}"
        )


def delete_file(file_path: str) -> bool:
    """
    删除文件

    Args:
        file_path: 文件路径（相对路径）

    Returns:
        是否删除成功
    """
    try:
        full_path = os.path.join(settings.FILE_STORAGE_PATH, file_path)
        if os.path.exists(full_path):
            os.remove(full_path)
            return True
        return False
    except Exception as e:
        logger.error(f"删除文件失败: {file_path}, 错误: {str(e)}")
        return False


def generate_file_url(file_path: str) -> str:
    """
    生成文件访问URL

    Args:
        file_path: 文件路径（相对路径）

    Returns:
        文件访问URL
    """
    if not file_path:
        return ""

    # 如果已经是完整的URL，直接返回
    if file_path.startswith(("http://", "https://")):
        return file_path

    # 生成基于配置的URL
    base_url = settings.FILE_SERVER_BASE_URL.rstrip("/")
    return f"{base_url}/{file_path.lstrip('/')}"


def validate_image_file(upload_file: UploadFile, allowed_types: list = None) -> bool:
    """
    验证图片文件

    Args:
        upload_file: 上传的文件对象
        allowed_types: 允许的文件类型

    Returns:
        是否验证通过

    Raises:
        HTTPException: 如果文件类型不允许
    """
    if allowed_types is None:
        allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]

    # 检查文件大小（最大5MB）
    max_size = 5 * 1024 * 1024  # 5MB
    if upload_file.size > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"文件大小不能超过 {max_size // (1024 * 1024)}MB"
        )

    # 检查文件类型
    content_type = upload_file.content_type
    if content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"不支持的文件类型: {content_type}. 支持的类型: {', '.join(allowed_types)}"
        )

    # 使用magic库进一步验证文件类型
    try:
        # 读取文件开头部分进行类型检测
        file_start = upload_file.file.read(2048)
        upload_file.file.seek(0)  # 重置文件指针

        detected_type = magic.from_buffer(file_start, mime=True)
        if detected_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=f"文件类型不匹配: 检测到 {detected_type}, 期望 {content_type}"
            )
    except Exception as e:
        logger.warning(f"文件类型检测失败: {str(e)}")
        # 如果magic检测失败，仍然信任content_type

    return True


def get_file_size(file_path: str) -> Optional[int]:
    """
    获取文件大小

    Args:
        file_path: 文件路径（相对路径）

    Returns:
        文件大小（字节），如果文件不存在则返回None
    """
    try:
        full_path = os.path.join(settings.FILE_STORAGE_PATH, file_path)
        if os.path.exists(full_path):
            return os.path.getsize(full_path)
        return None
    except Exception as e:
        logger.error(f"获取文件大小失败: {file_path}, 错误: {str(e)}")
        return None


def get_file_info(file_path: str) -> Optional[dict]:
    """
    获取文件信息

    Args:
        file_path: 文件路径（相对路径）

    Returns:
        文件信息字典，如果文件不存在则返回None
    """
    try:
        full_path = os.path.join(settings.FILE_STORAGE_PATH, file_path)
        if not os.path.exists(full_path):
            return None

        stat_info = os.stat(full_path)

        return {
            "name": os.path.basename(file_path),
            "path": file_path,
            "size": stat_info.st_size,
            "created_at": stat_info.st_ctime,
            "modified_at": stat_info.st_mtime,
            "url": generate_file_url(file_path)
        }
    except Exception as e:
        logger.error(f"获取文件信息失败: {file_path}, 错误: {str(e)}")
        return None


def resize_image(file_path: str, max_width: int, max_height: int) -> bool:
    """
    调整图片尺寸

    Args:
        file_path: 文件路径（相对路径）
        max_width: 最大宽度
        max_height: 最大高度

    Returns:
        是否调整成功
    """
    try:
        # 检查是否安装了PIL库
        try:
            from PIL import Image
        except ImportError:
            logger.warning("PIL库未安装，无法调整图片尺寸")
            return False

        full_path = os.path.join(settings.FILE_STORAGE_PATH, file_path)
        if not os.path.exists(full_path):
            return False

        # 打开图片
        with Image.open(full_path) as img:
            # 计算新的尺寸，保持宽高比
            img.thumbnail((max_width, max_height))

            # 保存调整后的图片
            img.save(full_path, optimize=True, quality=85)

        return True

    except Exception as e:
        logger.error(f"调整图片尺寸失败: {file_path}, 错误: {str(e)}")
        return False


def compress_image(file_path: str, quality: int = 85) -> bool:
    """
    压缩图片

    Args:
        file_path: 文件路径（相对路径）
        quality: 压缩质量 (0-100)

    Returns:
        是否压缩成功
    """
    try:
        # 检查是否安装了PIL库
        try:
            from PIL import Image
        except ImportError:
            logger.warning("PIL库未安装，无法压缩图片")
            return False

        full_path = os.path.join(settings.FILE_STORAGE_PATH, file_path)
        if not os.path.exists(full_path):
            return False

        # 打开图片
        with Image.open(full_path) as img:
            # 保存压缩后的图片
            if img.mode in ('RGBA', 'LA'):
                # 保留透明度
                img.save(full_path, optimize=True, quality=quality)
            else:
                # 转换为RGB模式（去除透明度）
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                img.save(full_path, optimize=True, quality=quality)

        return True

    except Exception as e:
        logger.error(f"压缩图片失败: {file_path}, 错误: {str(e)}")
        return False