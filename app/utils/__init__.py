# utils/__init__.py
"""
工具函数模块
提供各种辅助函数和工具类
"""

from .date_utils import (
    parse_date_string,
    get_period_start,
    get_period_end,
    is_same_day,
    is_same_week,
    is_same_month,
    format_date,
    format_datetime,
    get_days_between,
    add_days,
    get_start_of_day,
    get_end_of_day,
    get_age
)

from .frequency_utils import (
    can_complete_task,
    get_max_completions,
    validate_frequency_config,
    get_next_available_time
)

from .cache_utils import CacheManager

from .chart_utils import (
    generate_line_chart_data,
    generate_bar_chart_data,
    generate_pie_chart_data,
    generate_affinity_chart,
    generate_completion_chart,
    generate_achievement_chart,
    generate_daily_completion_chart,
    generate_comparison_chart
)

from .security_utils import (
    encrypt_data,
    decrypt_data,
    generate_random_string,
    hash_password,
    verify_password,
    generate_hmac_signature,
    verify_hmac_signature,
    generate_api_key,
    generate_csrf_token,
    sanitize_input,
    validate_password_strength
)

from .file_utils import (
    save_uploaded_file,
    delete_file,
    generate_file_url,
    validate_image_file,
    get_file_size,
    get_file_info,
    resize_image,
    compress_image
)

from .validation_utils import (
    validate_email,
    validate_phone,
    validate_url,
    validate_date_string,
    validate_datetime_string,
    validate_integer,
    validate_float,
    validate_string,
    validate_enum,
    validate_json_string,
    validate_chinese_chars,
    validate_alphanumeric,
    validate_password_strength,
    validate_credit_card,
    validate_id_card
)

# 导出所有工具函数和类
__all__ = [
    "parse_date_string",
    "get_period_start",
    "get_period_end",
    "is_same_day",
    "is_same_week",
    "is_same_month",
    "format_date",
    "format_datetime",
    "get_days_between",
    "add_days",
    "get_start_of_day",
    "get_end_of_day",
    "get_age",
    "can_complete_task",
    "get_max_completions",
    "validate_frequency_config",
    "get_next_available_time",
    "CacheManager",
    "generate_line_chart_data",
    "generate_bar_chart_data",
    "generate_pie_chart_data",
    "generate_affinity_chart",
    "generate_completion_chart",
    "generate_achievement_chart",
    "generate_daily_completion_chart",
    "generate_comparison_chart",
    "encrypt_data",
    "decrypt_data",
    "generate_random_string",
    "hash_password",
    "verify_password",
    "generate_hmac_signature",
    "verify_hmac_signature",
    "generate_api_key",
    "generate_csrf_token",
    "sanitize_input",
    "validate_password_strength",
    "save_uploaded_file",
    "delete_file",
    "generate_file_url",
    "validate_image_file",
    "get_file_size",
    "get_file_info",
    "resize_image",
    "compress_image",
    "validate_email",
    "validate_phone",
    "validate_url",
    "validate_date_string",
    "validate_datetime_string",
    "validate_integer",
    "validate_float",
    "validate_string",
    "validate_enum",
    "validate_json_string",
    "validate_chinese_chars",
    "validate_alphanumeric",
    "validate_password_strength",
    "validate_credit_card",
    "validate_id_card"
]