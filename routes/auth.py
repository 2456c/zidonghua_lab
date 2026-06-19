"""认证路由 — 登录、注册、退出、个人资料"""

from flask import (Blueprint, render_template, request, redirect,
                   url_for, flash, session)
from flask_login import login_user, logout_user, login_required, current_user

from services.auth_service import register_user, authenticate_user, change_password

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/')
def index():
    """首页 — 根据登录状态跳转"""
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard'))
    return redirect(url_for('auth.login'))


# ── 注册 ──────────────────────────────────────────────────

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册"""
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        confirm = request.form.get('confirm', '')

        success, errors = register_user(username, password, confirm)
        if success:
            flash('注册成功！请登录。', 'success')
            return redirect(url_for('auth.login'))

        for e in errors:
            flash(e, 'danger')
        return render_template('register.html')

    return render_template('register.html')


# ── 登录 ──────────────────────────────────────────────────

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录"""
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        user = authenticate_user(username, password)
        if user:
            login_user(user, remember=remember)
            session['login_time'] = True
            flash(f'欢迎回来，{username}！', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('auth.dashboard'))
        else:
            flash('用户名或密码错误。', 'danger')

    return render_template('login.html')


# ── 退出 ──────────────────────────────────────────────────

@auth_bp.route('/logout')
@login_required
def logout():
    """退出登录"""
    logout_user()
    session.clear()
    flash('已退出登录。', 'info')
    return redirect(url_for('auth.login'))


# ── 个人资料 ──────────────────────────────────────────────

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """修改个人资料（修改密码）"""
    if request.method == 'POST':
        old_password = request.form.get('old_password', '')
        new_password = request.form.get('new_password', '')
        confirm = request.form.get('confirm', '')

        success, errors = change_password(
            current_user, old_password, new_password, confirm
        )
        if success:
            flash('密码修改成功！', 'success')
            return redirect(url_for('auth.dashboard'))

        for e in errors:
            flash(e, 'danger')

    return render_template('profile.html')


# ── 仪表盘（统计概览）────────────────────────────────────

@auth_bp.route('/dashboard')
@login_required
def dashboard():
    """主仪表盘 — 消费概览 + 图表"""
    from services.stats_service import get_summary, get_category_stats, get_daily_trend
    from models.bill import Bill

    summary = get_summary(current_user)
    inc_labels, inc_values, exp_labels, exp_values = get_category_stats(current_user)
    labels, inc_daily, exp_daily = get_daily_trend(current_user)

    return render_template(
        'dashboard.html',
        summary=summary,
        income_labels=inc_labels,
        income_values=inc_values,
        expense_labels=exp_labels,
        expense_values=exp_values,
        daily_labels=labels,
        daily_income=inc_daily,
        daily_expense=exp_daily,
        income_categories=Bill.INCOME_CATEGORIES,
        expense_categories=Bill.EXPENSE_CATEGORIES,
    )
