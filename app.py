"""个人记账管理系统 — 应用入口

运行方式:
    python app.py                        # 开发模式（SQLite）
    DATABASE_URL=mysql+pymysql://... python app.py   # MySQL 模式
"""

import os

from flask import Flask, render_template
from flask_login import LoginManager

from config.config import config_map
from models import db
from routes import register_all_blueprints


def create_app(config_name: str = None) -> Flask:
    """应用工厂

    Args:
        config_name: 'development' / 'testing' / 'production'，
                     默认从环境变量 FLASK_ENV 读取，否则为 'development'

    Returns:
        配置完成的 Flask 应用实例
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)

    # 加载配置
    config_class = config_map.get(config_name, config_map['default'])
    app.config.from_object(config_class)

    # 允许环境变量覆盖 DATABASE_URL
    db_url = os.environ.get('DATABASE_URL')
    if db_url:
        app.config['SQLALCHEMY_DATABASE_URI'] = db_url

    # 初始化扩展
    db.init_app(app)

    # 登录管理器
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录后再访问该页面。'

    @login_manager.user_loader
    def load_user(user_id):
        from models.user import User
        return db.session.get(User, int(user_id))

    # 注册蓝图
    register_all_blueprints(app)

    # 初始化数据库
    with app.app_context():
        db.create_all()
        # 自动创建默认管理员（可通过配置关闭）
        if app.config.get('AUTO_CREATE_ADMIN', True):
            from models.user import User
            admin_username = app.config.get('ADMIN_USERNAME', 'admin')
            admin_password = app.config.get('ADMIN_PASSWORD', 'admin123')
            if not User.query.filter_by(username=admin_username).first():
                admin = User(username=admin_username, role='admin')
                admin.set_password(admin_password)
                db.session.add(admin)
                db.session.commit()

    # ── 错误处理 ──────────────────────────────────────────

    @app.errorhandler(404)
    def not_found(e):
        return render_template('error.html', code=404,
                               message='页面不存在'), 404

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        return render_template('error.html', code=500,
                               message='服务器内部错误'), 500

    return app


# ── 直接运行入口 ──────────────────────────────────────────

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
