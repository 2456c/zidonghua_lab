"""认证服务 — 注册、登录、密码修改等业务逻辑"""

from typing import Optional, Tuple, List

from models import db
from models.user import User


def register_user(username: str, password: str, confirm: str) -> Tuple[bool, List[str]]:
    """用户注册

    Args:
        username: 用户名（3~20 位）
        password: 密码（6~20 位）
        confirm:  确认密码

    Returns:
        (success, errors): success 为 True 表示注册成功，
                           errors 为错误消息列表
    """
    errors = []

    # 用户名校验
    username = username.strip() if username else ''
    if not username or len(username) < 3 or len(username) > 20:
        errors.append('用户名长度需为 3~20 位。')

    # 密码校验
    if len(password) < 6 or len(password) > 20:
        errors.append('密码长度需为 6~20 位。')

    # 两次密码一致性
    if password != confirm:
        errors.append('两次输入的密码不一致。')

    # 用户名唯一性
    if User.query.filter_by(username=username).first():
        errors.append('用户名已被注册。')

    if errors:
        return False, errors

    # 创建用户
    user = User(username=username, role='user')
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return True, []


def authenticate_user(username: str, password: str) -> Optional[User]:
    """验证用户登录

    Args:
        username: 用户名
        password: 明文密码

    Returns:
        验证成功返回 User 对象，失败返回 None
    """
    if not username or not password:
        return None

    user = User.query.filter_by(username=username.strip()).first()
    if user and user.check_password(password):
        return user
    return None


def change_password(user: User, old_password: str,
                    new_password: str, confirm: str) -> Tuple[bool, List[str]]:
    """修改用户密码

    Args:
        user:         当前登录用户
        old_password: 原密码
        new_password: 新密码
        confirm:      确认新密码

    Returns:
        (success, errors)
    """
    errors = []

    if not user.check_password(old_password):
        errors.append('原密码不正确。')

    if len(new_password) < 6 or len(new_password) > 20:
        errors.append('新密码长度需为 6~20 位。')

    if new_password != confirm:
        errors.append('两次输入的新密码不一致。')

    if errors:
        return False, errors

    user.set_password(new_password)
    db.session.commit()
    return True, []
