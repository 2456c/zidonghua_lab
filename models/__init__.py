"""数据模型包 — 统一导出 SQLAlchemy 实例和所有模型"""

from flask_sqlalchemy import SQLAlchemy

# 全局数据库实例，由 app 工厂调用 db.init_app(app) 完成初始化
db = SQLAlchemy()

from models.user import User   # noqa: E402, F401
from models.bill import Bill   # noqa: E402, F401
