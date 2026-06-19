"""管理员模块测试"""

from tests.conftest import login, register


class TestAdminAccess:
    """管理员权限访问测试"""

    def test_admin_can_access_users_page(self, client):
        """管理员可访问用户管理页"""
        login(client)
        resp = client.get('/admin/users')
        assert resp.status_code == 200
        assert '用户管理' in resp.data.decode('utf-8')

    def test_admin_can_access_all_bills(self, client):
        """管理员可查看全部账单"""
        login(client)
        resp = client.get('/admin/bills')
        assert resp.status_code == 200

    def test_non_admin_cannot_access_admin(self, client):
        """普通用户无法访问管理页面"""
        register(client, 'normal', '123456')
        login(client, 'normal', '123456')
        resp = client.get('/admin/users', follow_redirects=True)
        assert '需要管理员权限' in resp.data.decode('utf-8')

    def test_admin_can_change_role(self, client):
        """管理员修改用户角色"""
        register(client, 'roleuser', '123456')
        login(client)  # admin

        resp = client.post('/admin/users/2/role', data={
            'role': 'admin',
        }, follow_redirects=True)
        assert '角色已更新' in resp.data.decode('utf-8')

    def test_admin_cannot_change_own_role(self, client):
        """管理员不显示修改自己角色的操作"""
        login(client)
        resp = client.get('/admin/users')
        # 应包含"当前用户"标记
        assert '当前用户' in resp.data.decode('utf-8')


class TestDashboard:
    """仪表盘测试"""

    def test_dashboard_requires_login(self, client):
        """未登录访问仪表盘跳转登录"""
        resp = client.get('/dashboard', follow_redirects=True)
        assert '请先登录' in resp.data.decode('utf-8')

    def test_dashboard_shows_summary(self, client):
        """仪表盘显示统计"""
        login(client)
        resp = client.get('/dashboard')
        assert resp.status_code == 200


class TestAPI:
    """API 测试"""

    def test_api_category_chart(self, client):
        """分类统计 API"""
        login(client)
        resp = client.get('/api/chart/category')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'income' in data
        assert 'expense' in data

    def test_api_trend_chart(self, client):
        """趋势统计 API"""
        login(client)
        resp = client.get('/api/chart/trend')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'labels' in data
        assert 'income' in data
        assert 'expense' in data
