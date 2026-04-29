"""
API工具函数
"""

def get_enum_value(enum_or_str):
    """安全获取枚举值，处理字符串和枚举对象两种情况"""
    if hasattr(enum_or_str, 'value'):
        return enum_or_str.value
    return enum_or_str