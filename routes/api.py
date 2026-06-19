"""API 路由 — 为前端图表提供 JSON 数据"""

from flask import Blueprint, jsonify
from flask_login import login_required, current_user

from services.stats_service import get_category_stats, get_daily_trend

api_bp = Blueprint('api', __name__)


@api_bp.route('/chart/category')
@login_required
def api_category_chart():
    """分类统计 JSON 数据"""
    inc_labels, inc_values, exp_labels, exp_values = get_category_stats(current_user)
    return jsonify({
        'income': {
            'labels': inc_labels,
            'values': inc_values,
        },
        'expense': {
            'labels': exp_labels,
            'values': exp_values,
        },
    })


@api_bp.route('/chart/trend')
@login_required
def api_trend_chart():
    """近 7 天趋势 JSON 数据"""
    labels, inc_daily, exp_daily = get_daily_trend(current_user)
    return jsonify({
        'labels': labels,
        'income': inc_daily,
        'expense': exp_daily,
    })
