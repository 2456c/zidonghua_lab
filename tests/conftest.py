"""pytest 配置及共享 fixtures"""

import os
import tempfile
import pytest

from app import create_app
from models import db
from models.user import User


@pytest.fixture
def app():
    """创建测试 Flask 应用 — 使用临时 SQLite 数据库"""
    db_fd, db_path = tempfile.mkstemp(suffix='.db')

    app = create_app('testing')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path

    with app.app_context():
        db.create_all()
        # 创建测试管理员
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', role='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()

    yield app

    # 清理
    with app.app_context():
        db.session.remove()
        db.engine.dispose()
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    """测试客户端"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """CLI 测试运行器"""
    return app.test_cli_runner()


# ── 辅助函数 ──────────────────────────────────────────────

def login(client, username='admin', password='admin123'):
    """快捷登录，返回 response"""
    return client.post('/login', data={
        'username': username,
        'password': password,
    }, follow_redirects=True)


def register(client, username, password, confirm=None):
    """快捷注册"""
    return client.post('/register', data={
        'username': username,
        'password': password,
        'confirm': confirm or password,
    }, follow_redirects=True)


def add_bill(client, amount, bill_type='expense', category='餐饮',
             record_date='2024-06-01', remark=''):
    """快捷新增账单"""
    return client.post('/bills/add', data={
        'amount': str(amount),
        'type': bill_type,
        'category': category,
        'record_date': record_date,
        'remark': remark,
    }, follow_redirects=True)
