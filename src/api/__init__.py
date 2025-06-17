"""
API接口模块
提供Web API和主要的系统接口
"""

from .main import Paper2Meeting
from .endpoints import app

__all__ = ["Paper2Meeting", "app"] 