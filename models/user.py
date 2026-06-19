"""用户模型"""

from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from models import db


class User(UserMixin, db.Model):
    """用户表"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(20), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')  # 'user' / 'admin'
    create_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # 与账单的一对多关联
    bills = db.relationship(
        'Bill', backref='owner', lazy='dynamic',
        cascade='all, delete-orphan'
    )

    # ── 密码处理 ──────────────────────────────────────────

    def set_password(self, password: str) -> None:
        """设置密码（自动哈希）"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """校验密码是否正确"""
        return check_password_hash(self.password_hash, password)

    # ── 角色判断 ──────────────────────────────────────────

    def is_admin(self) -> bool:
        """判断当前用户是否为管理员"""
        return self.role == 'admin'

    # ── 序列化 ────────────────────────────────────────────

    def to_dict(self) -> dict:
        """转为字典（不含密码哈希）"""
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'create_time': self.create_time.isoformat() if self.create_time else '',
        }

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'
