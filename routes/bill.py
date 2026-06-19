"""账单路由 — 收支记录的增删改查"""

from datetime import datetime

from flask import (Blueprint, render_template, request, redirect,
                   url_for, flash)
from flask_login import login_required, current_user

from services.bill_service import (
    get_user_bills, get_bill_by_id, create_bill, update_bill, delete_bill
)
from models.bill import Bill

bill_bp = Blueprint('bill', __name__)


# ── 列表（含筛选）─────────────────────────────────────────

@bill_bp.route('/')
@bill_bp.route('')
@login_required
def bill_list():
    """账单列表 — 支持按类型、类别、日期、关键词筛选"""
    bill_type = request.args.get('type', '')
    category = request.args.get('category', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    keyword = request.args.get('keyword', '')

    bills = get_user_bills(
        current_user,
        bill_type=bill_type,
        category=category,
        date_from=date_from,
        date_to=date_to,
        keyword=keyword,
    )

    return render_template(
        'bills.html',
        bills=bills,
        income_categories=Bill.INCOME_CATEGORIES,
        expense_categories=Bill.EXPENSE_CATEGORIES,
        filters={'type': bill_type, 'category': category,
                 'date_from': date_from, 'date_to': date_to,
                 'keyword': keyword},
    )


# ── 新增 ──────────────────────────────────────────────────

@bill_bp.route('/add', methods=['GET', 'POST'])
@login_required
def bill_add():
    """新增收支记录"""
    if request.method == 'POST':
        try:
            amount = float(request.form.get('amount', 0))
            bill_type = request.form.get('type', 'expense')
            category = request.form.get('category', '其他')
            date_str = request.form.get('record_date', '')
            record_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            remark = request.form.get('remark', '')

            create_bill(current_user, amount, bill_type,
                       category, record_date, remark)
            flash('记录添加成功！', 'success')
            return redirect(url_for('bill.bill_list'))
        except (ValueError, TypeError):
            flash('请输入合法的金额和日期。', 'danger')

    from datetime import date
    return render_template(
        'bill_form.html',
        bill=None,
        income_categories=Bill.INCOME_CATEGORIES,
        expense_categories=Bill.EXPENSE_CATEGORIES,
        today=date.today().isoformat(),
    )


# ── 编辑 ──────────────────────────────────────────────────

@bill_bp.route('/edit/<int:bill_id>', methods=['GET', 'POST'])
@login_required
def bill_edit(bill_id: int):
    """编辑收支记录"""
    bill = get_bill_by_id(current_user, bill_id)
    if not bill:
        flash('无权访问此记录或记录不存在。', 'danger')
        return redirect(url_for('bill.bill_list'))

    if request.method == 'POST':
        try:
            amount = float(request.form.get('amount', 0))
            bill_type = request.form.get('type', 'expense')
            category = request.form.get('category', '其他')
            date_str = request.form.get('record_date', '')
            record_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            remark = request.form.get('remark', '')

            success, message = update_bill(
                bill, amount, bill_type, category, record_date, remark
            )
            flash(message, 'success' if success else 'danger')
            if success:
                return redirect(url_for('bill.bill_list'))
        except (ValueError, TypeError):
            flash('请输入合法的金额和日期。', 'danger')

    return render_template(
        'bill_form.html',
        bill=bill,
        income_categories=Bill.INCOME_CATEGORIES,
        expense_categories=Bill.EXPENSE_CATEGORIES,
    )


# ── 删除 ──────────────────────────────────────────────────

@bill_bp.route('/delete/<int:bill_id>', methods=['POST'])
@login_required
def bill_delete(bill_id: int):
    """删除收支记录"""
    success, message = delete_bill(current_user, bill_id)
    flash(message, 'info' if success else 'danger')
    return redirect(url_for('bill.bill_list'))
