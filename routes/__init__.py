"""路由包 — Blueprint 注册"""


def register_all_blueprints(app):
    """向 Flask 应用注册所有蓝图"""
    from routes.auth import auth_bp
    from routes.bill import bill_bp
    from routes.admin import admin_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp, url_prefix='/')
    app.register_blueprint(bill_bp, url_prefix='/bills')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(api_bp, url_prefix='/api')
