"""管理员路由 — 用户管理、全局账单查看"""

from functools import wraps

from flask import (Blueprint, render_template, request, redirect,
                   url_for, flash)
from flask_login import login_required, current_user

from models import db
from models.user import User
from models.bill import Bill

admin_bp = Blueprint('admin', __name__)


# ── 权限装饰器 ────────────────────────────────────────────

def admin_required(f):
    """管理员权限装饰器"""
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin():
            flash('需要管理员权限。', 'danger')
            return redirect(url_for('auth.dashboard'))
        return f(*args, **kwargs)
    return decorated


# ── 用户管理 ──────────────────────────────────────────────

@admin_bp.route('/users')
@admin_required
def admin_users():
    """查看所有用户"""
    users = User.query.order_by(User.id).all()
    return render_template('admin_users.html', users=users)


@admin_bp.route('/users/<int:user_id>/role', methods=['POST'])
@admin_required
def admin_change_role(user_id: int):
    """修改用户角色"""
    user = User.query.get_or_404(user_id)
    new_role = request.form.get('role', 'user')
    if new_role not in ('user', 'admin'):
        flash('无效角色。', 'danger')
        return redirect(url_for('admin.admin_users'))

    user.role = new_role
    db.session.commit()
    flash(f'用户「{user.username}」角色已更新为 {new_role}。', 'success')
    return redirect(url_for('admin.admin_users'))


# ── 全部账单 ──────────────────────────────────────────────

@admin_bp.route('/bills')
@admin_required
def admin_bills():
    """查看所有用户收支记录"""
    bills = Bill.query.order_by(Bill.record_date.desc(), Bill.id.desc()).all()
    return render_template(
        'admin_bills.html',
        bills=bills,
        income_categories=Bill.INCOME_CATEGORIES,
        expense_categories=Bill.EXPENSE_CATEGORIES,
    )
