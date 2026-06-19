"""账单（收支记录）模型"""

from datetime import datetime, timezone

from models import db


class Bill(db.Model):
    """收支记录表"""
    __tablename__ = 'bills'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    type = db.Column(db.String(10), nullable=False, default='expense')  # 'income' / 'expense'
    category = db.Column(db.String(50), nullable=False, default='其他')
    amount = db.Column(db.Float, nullable=False)
    record_date = db.Column(db.Date, nullable=False, default=lambda: datetime.now(timezone.utc).date())
    remark = db.Column(db.String(200), default='')
    create_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # ── 预设类别 ──────────────────────────────────────────

    INCOME_CATEGORIES = ['工资', '奖金', '理财', '兼职', '其他']
    EXPENSE_CATEGORIES = ['餐饮', '交通', '购物', '住房', '娱乐',
                          '医疗', '教育', '通讯', '服饰', '其他']

    @classmethod
    def get_categories(cls, bill_type: str = None) -> list:
        """获取类别列表

        Args:
            bill_type: 'income' / 'expense'，为 None 时返回全部
        """
        if bill_type == 'income':
            return cls.INCOME_CATEGORIES
        elif bill_type == 'expense':
            return cls.EXPENSE_CATEGORIES
        return cls.INCOME_CATEGORIES + cls.EXPENSE_CATEGORIES

    # ── 序列化 ────────────────────────────────────────────

    def to_dict(self) -> dict:
        """转为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'category': self.category,
            'amount': self.amount,
            'record_date': self.record_date.isoformat() if self.record_date else '',
            'remark': self.remark,
            'create_time': self.create_time.isoformat() if self.create_time else '',
        }

    def __repr__(self):
        type_label = '收入' if self.type == 'income' else '支出'
        return f'<Bill {self.id} [{type_label}] ¥{self.amount} {self.category}>'
