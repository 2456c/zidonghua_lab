"""应用配置模块

支持开发、测试、生产三种环境配置。
数据库默认使用 SQLite，可通过环境变量 DATABASE_URL 切换为 MySQL。
"""

import os

basedir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


class BaseConfig:
    """基础配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # 是否在首次启动时自动创建测试管理员账号
    AUTO_CREATE_ADMIN = True
    ADMIN_USERNAME = 'admin'
    ADMIN_PASSWORD = 'admin123'


class DevConfig(BaseConfig):
    """开发环境配置 — 默认使用 SQLite"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///' + os.path.join(basedir, 'data.db')
    )


class TestConfig(BaseConfig):
    """测试环境配置 — 使用内存 SQLite（或临时文件）"""
    TESTING = True
    WTF_CSRF_ENABLED = False
    AUTO_CREATE_ADMIN = True
    # 测试时由 conftest.py 动态设置为临时文件路径
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


class ProdConfig(BaseConfig):
    """生产环境配置 — 使用 MySQL"""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'mysql+pymysql://root:password@localhost:3306/accounting_db?charset=utf8mb4'
    )


# 配置映射
config_map = {
    'development': DevConfig,
    'testing': TestConfig,
    'production': ProdConfig,
    'default': DevConfig,
}
