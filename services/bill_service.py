"""账单服务 — 收支记录 CRUD 及权限校验"""

from datetime import datetime, date
from typing import Optional, List, Tuple

from models import db
from models.user import User
from models.bill import Bill


# ── 权限辅助 ──────────────────────────────────────────────

def _can_modify(user: User, bill: Bill) -> bool:
    """检查用户是否有权修改/删除指定账单"""
    return user.is_admin() or bill.user_id == user.id


# ── 查询 ──────────────────────────────────────────────────

def get_user_bills(user: User,
                   bill_type: str = '',
                   category: str = '',
                   date_from: str = '',
                   date_to: str = '',
                   keyword: str = '') -> List[Bill]:
    """获取用户可查看的账单列表（支持筛选）

    管理员返回全部账单，普通用户仅返回自己的账单。
    """
    if user.is_admin():
        query = Bill.query
    else:
        query = Bill.query.filter_by(user_id=user.id)

    if bill_type:
        query = query.filter(Bill.type == bill_type)
    if category:
        query = query.filter(Bill.category == category)
    if date_from:
        try:
            d = datetime.strptime(date_from, '%Y-%m-%d').date()
            query = query.filter(Bill.record_date >= d)
        except ValueError:
            pass
    if date_to:
        try:
            d = datetime.strptime(date_to, '%Y-%m-%d').date()
            query = query.filter(Bill.record_date <= d)
        except ValueError:
            pass
    if keyword:
        query = query.filter(Bill.remark.contains(keyword))

    return query.order_by(Bill.record_date.desc(), Bill.id.desc()).all()


def get_bill_by_id(user: User, bill_id: int) -> Optional[Bill]:
    """按 ID 获取账单（含权限校验）"""
    bill = Bill.query.get(bill_id)
    if not bill:
        return None
    if not _can_modify(user, bill):
        return None
    return bill


# ── 增删改 ────────────────────────────────────────────────

def create_bill(user: User, amount: float, bill_type: str,
                category: str, record_date: date,
                remark: str = '') -> Bill:
    """创建账单

    Raises:
        ValueError: 金额 ≤ 0 时抛出
    """
    if amount <= 0:
        raise ValueError('金额必须大于 0。')

    bill = Bill(
        user_id=user.id,
        type=bill_type,
        category=category or '其他',
        amount=amount,
        record_date=record_date,
        remark=remark.strip() if remark else '',
    )
    db.session.add(bill)
    db.session.commit()
    return bill


def update_bill(bill: Bill, amount: float, bill_type: str,
                category: str, record_date: date,
                remark: str = '') -> Tuple[bool, str]:
    """更新账单

    Returns:
        (success, message)
    """
    if amount <= 0:
        return False, '金额必须大于 0。'

    bill.type = bill_type
    bill.amount = amount
    bill.category = category or '其他'
    bill.record_date = record_date
    bill.remark = remark.strip() if remark else ''
    db.session.commit()
    return True, '账单修改成功！'


def delete_bill(user: User, bill_id: int) -> Tuple[bool, str]:
    """删除账单（含权限校验）

    Returns:
        (success, message)
    """
    bill = Bill.query.get(bill_id)
    if not bill:
        return False, '账单不存在。'
    if not _can_modify(user, bill):
        return False, '无权删除此账单。'

    db.session.delete(bill)
    db.session.commit()
    return True, '账单已删除。'
