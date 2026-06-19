"""统计服务 — 仪表盘数据聚合"""

from datetime import datetime, timedelta, date
from collections import defaultdict
from typing import Dict, List, Tuple

from models.user import User
from models.bill import Bill


def get_summary(user: User) -> dict:
    """获取用户可见的汇总统计

    Returns:
        {
            'total_count': int,       # 总记录数
            'income_count': int,      # 收入笔数
            'expense_count': int,     # 支出笔数
            'total_income': float,    # 总收入
            'total_expense': float,   # 总支出
            'balance': float,         # 结余
            'user_count': int,        # 用户总数（仅管理员可见全体）
        }
    """
    if user.is_admin():
        bills = Bill.query
    else:
        bills = Bill.query.filter_by(user_id=user.id)

    all_bills = bills.all()

    total_income = sum(b.amount for b in all_bills if b.type == 'income')
    total_expense = sum(b.amount for b in all_bills if b.type == 'expense')

    result = {
        'total_count': len(all_bills),
        'income_count': sum(1 for b in all_bills if b.type == 'income'),
        'expense_count': sum(1 for b in all_bills if b.type == 'expense'),
        'total_income': round(total_income, 2),
        'total_expense': round(total_expense, 2),
        'balance': round(total_income - total_expense, 2),
        'user_count': User.query.count() if user.is_admin() else 0,
    }
    return result


def get_category_stats(user: User) -> Tuple[List[str], List[float], List[str], List[float]]:
    """按类别汇总收支

    Returns:
        (income_labels, income_values, expense_labels, expense_values)
    """
    if user.is_admin():
        bills = Bill.query.all()
    else:
        bills = Bill.query.filter_by(user_id=user.id).all()

    income_stats: Dict[str, float] = defaultdict(float)
    expense_stats: Dict[str, float] = defaultdict(float)

    for b in bills:
        if b.type == 'income':
            income_stats[b.category] += b.amount
        else:
            expense_stats[b.category] += b.amount

    return (
        list(income_stats.keys()),
        [round(v, 2) for v in income_stats.values()],
        list(expense_stats.keys()),
        [round(v, 2) for v in expense_stats.values()],
    )


def get_daily_trend(user: User, days: int = 7) -> Tuple[List[str], List[float], List[float]]:
    """获取最近 N 天的每日收支趋势

    Returns:
        (labels, income_values, expense_values)
    """
    if user.is_admin():
        base_query = Bill.query
    else:
        base_query = Bill.query.filter_by(user_id=user.id)

    today = date.today()
    labels = []
    income_values = []
    expense_values = []

    for i in range(days - 1, -1, -1):
        d = today - timedelta(days=i)
        labels.append(d.strftime('%m-%d'))
        day_bills = base_query.filter(Bill.record_date == d).all()
        income_values.append(
            round(sum(b.amount for b in day_bills if b.type == 'income'), 2)
        )
        expense_values.append(
            round(sum(b.amount for b in day_bills if b.type == 'expense'), 2)
        )

    return labels, income_values, expense_values
