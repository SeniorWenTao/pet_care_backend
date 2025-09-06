# utils/chart_utils.py
"""
图表生成工具函数
处理图表数据生成和格式化
"""

from typing import List, Dict, Any, Optional
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


def generate_line_chart_data(labels: List[str], data: List[Any], **kwargs) -> Dict[str, Any]:
    """
    生成折线图数据

    Args:
        labels: X轴标签
        data: 数据值
        **kwargs: 其他参数

    Returns:
        折线图数据字典
    """
    return {
        "type": "line",
        "data": {
            "labels": labels,
            "datasets": [{
                "label": kwargs.get("label", "数据"),
                "data": data,
                "borderColor": kwargs.get("borderColor", "rgb(75, 192, 192)"),
                "backgroundColor": kwargs.get("backgroundColor", "rgba(75, 192, 192, 0.2)"),
                "fill": kwargs.get("fill", True),
            }]
        },
        "options": {
            "responsive": True,
            "plugins": {
                "title": {
                    "display": True,
                    "text": kwargs.get("title", "折线图")
                }
            }
        }
    }


def generate_bar_chart_data(labels: List[str], data: List[Any], **kwargs) -> Dict[str, Any]:
    """
    生成柱状图数据

    Args:
        labels: X轴标签
        data: 数据值
        **kwargs: 其他参数

    Returns:
        柱状图数据字典
    """
    return {
        "type": "bar",
        "data": {
            "labels": labels,
            "datasets": [{
                "label": kwargs.get("label", "数据"),
                "data": data,
                "backgroundColor": kwargs.get("backgroundColor", "rgba(75, 192, 192, 0.6)"),
                "borderColor": kwargs.get("borderColor", "rgb(75, 192, 192)"),
                "borderWidth": kwargs.get("borderWidth", 1),
            }]
        },
        "options": {
            "responsive": True,
            "plugins": {
                "title": {
                    "display": True,
                    "text": kwargs.get("title", "柱状图")
                }
            }
        }
    }


def generate_pie_chart_data(labels: List[str], data: List[Any], **kwargs) -> Dict[str, Any]:
    """
    生成饼图数据

    Args:
        labels: 标签
        data: 数据值
        **kwargs: 其他参数

    Returns:
        饼图数据字典
    """
    # 生成颜色
    background_colors = kwargs.get("backgroundColors", [
        "rgba(255, 99, 132, 0.6)",
        "rgba(54, 162, 235, 0.6)",
        "rgba(255, 206, 86, 0.6)",
        "rgba(75, 192, 192, 0.6)",
        "rgba(153, 102, 255, 0.6)",
        "rgba(255, 159, 64, 0.6)"
    ])

    border_colors = kwargs.get("borderColors", [
        "rgb(255, 99, 132)",
        "rgb(54, 162, 235)",
        "rgb(255, 206, 86)",
        "rgb(75, 192, 192)",
        "rgb(153, 102, 255)",
        "rgb(255, 159, 64)"
    ])

    return {
        "type": "pie",
        "data": {
            "labels": labels,
            "datasets": [{
                "data": data,
                "backgroundColor": background_colors[:len(data)],
                "borderColor": border_colors[:len(data)],
                "borderWidth": kwargs.get("borderWidth", 1),
            }]
        },
        "options": {
            "responsive": True,
            "plugins": {
                "title": {
                    "display": True,
                    "text": kwargs.get("title", "饼图")
                }
            }
        }
    }


def generate_affinity_chart(affinities: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    生成好感度图表数据

    Args:
        affinities: 好感度数据列表

    Returns:
        图表数据字典
    """
    labels = [affinity["pet_name"] for affinity in affinities]
    data = [affinity["affinity_value"] for affinity in affinities]

    return generate_bar_chart_data(
        labels=labels,
        data=data,
        title="宠物好感度",
        label="好感度值"
    )


def generate_completion_chart(completions: List[Dict[str, Any]], days: int = 30) -> Dict[str, Any]:
    """
    生成任务完成情况图表数据

    Args:
        completions: 完成情况数据列表
        days: 天数

    Returns:
        图表数据字典
    """
    # 提取日期和完成次数
    dates = [comp["date"] for comp in completions]
    counts = [comp["count"] for comp in completions]

    return generate_line_chart_data(
        labels=dates,
        data=counts,
        title=f"最近{days}天任务完成情况",
        label="完成次数"
    )


def generate_achievement_chart(achievements: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    生成成就完成情况图表数据

    Args:
        achievements: 成就数据列表

    Returns:
        图表数据字典
    """
    labels = ["已解锁", "未解锁"]
    unlocked_count = sum(1 for a in achievements if a.get("unlocked", False))
    total_count = len(achievements)

    return generate_pie_chart_data(
        labels=labels,
        data=[unlocked_count, total_count - unlocked_count],
        title="成就完成情况"
    )


def generate_daily_completion_chart(daily_stats: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    生成每日完成情况图表数据

    Args:
        daily_stats: 每日统计数据

    Returns:
        图表数据字典
    """
    dates = [stat["date"] for stat in daily_stats]
    counts = [stat["count"] for stat in daily_stats]

    return generate_line_chart_data(
        labels=dates,
        data=counts,
        title="每日任务完成情况",
        label="完成次数"
    )


def generate_comparison_chart(labels: List[str], data_sets: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    生成对比图表数据

    Args:
        labels: X轴标签
        data_sets: 数据集列表

    Returns:
        图表数据字典
    """
    datasets = []
    colors = [
        ("rgba(255, 99, 132, 0.6)", "rgb(255, 99, 132)"),
        ("rgba(54, 162, 235, 0.6)", "rgb(54, 162, 235)"),
        ("rgba(255, 206, 86, 0.6)", "rgb(255, 206, 86)"),
        ("rgba(75, 192, 192, 0.6)", "rgb(75, 192, 192)"),
    ]

    for i, data_set in enumerate(data_sets):
        color_idx = i % len(colors)
        datasets.append({
            "label": data_set.get("label", f"数据集 {i + 1}"),
            "data": data_set["data"],
            "backgroundColor": colors[color_idx][0],
            "borderColor": colors[color_idx][1],
            "borderWidth": 1,
        })

    return {
        "type": "bar",
        "data": {
            "labels": labels,
            "datasets": datasets
        },
        "options": {
            "responsive": True,
            "plugins": {
                "title": {
                    "display": True,
                    "text": "数据对比"
                }
            }
        }
    }