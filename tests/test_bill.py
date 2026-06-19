"""账单模块测试 — CRUD + 权限 + 筛选"""

from tests.conftest import login, register, add_bill


class TestBillCRUD:
    """账单增删改查测试"""

    def test_add_expense(self, client):
        """新增支出"""
        login(client)
        resp = add_bill(client, 100, 'expense', '餐饮', '2024-06-01', '午餐')
        assert '记录添加成功' in resp.data.decode('utf-8')

    def test_add_income(self, client):
        """新增收入"""
        login(client)
        resp = add_bill(client, 5000, 'income', '工资', '2024-06-01', '月薪')
        assert '记录添加成功' in resp.data.decode('utf-8')

    def test_add_invalid_amount(self, client):
        """无效金额（≤0）"""
        login(client)
        resp = add_bill(client, -10)
        # 路由层捕获 ValueError 后统一提示
        assert '请输入合法的金额和日期' in resp.data.decode('utf-8')

    def test_edit_bill(self, client):
        """修改账单"""
        login(client)
        add_bill(client, 50, 'expense', '交通', '2024-06-01', '原始')

        resp = client.post('/bills/edit/1', data={
            'amount': '75',
            'type': 'expense',
            'category': '购物',
            'record_date': '2024-06-02',
            'remark': '修改后',
        }, follow_redirects=True)
        assert '账单修改成功' in resp.data.decode('utf-8')

    def test_delete_bill(self, client):
        """删除账单"""
        login(client)
        add_bill(client, 100)
        resp = client.post('/bills/delete/1', follow_redirects=True)
        assert '账单已删除' in resp.data.decode('utf-8')


class TestBillFilter:
    """账单筛选测试"""

    def test_filter_by_type(self, client):
        """按类型筛选"""
        login(client)
        add_bill(client, 100, 'expense', '餐饮', '2024-06-01', '午饭')
        add_bill(client, 5000, 'income', '工资', '2024-06-02', '月薪')

        resp = client.get('/bills?type=income')
        assert '工资' in resp.data.decode('utf-8')
        assert '午饭' not in resp.data.decode('utf-8')

    def test_filter_by_category(self, client):
        """按类别筛选"""
        login(client)
        add_bill(client, 100, 'expense', '餐饮', '2024-06-01', '')
        add_bill(client, 200, 'expense', '交通', '2024-06-02', '')

        resp = client.get('/bills?category=交通')
        assert '交通' in resp.data.decode('utf-8')
        # 类别下拉框中会出现"餐饮"选项，因此只验证筛选后的表格行
        assert '<td>交通</td>' in resp.data.decode('utf-8')

    def test_filter_by_keyword(self, client):
        """按关键词筛选"""
        login(client)
        add_bill(client, 100, 'expense', '餐饮', '2024-06-01', '肯德基')
        add_bill(client, 50, 'expense', '餐饮', '2024-06-02', '麦当劳')

        resp = client.get('/bills?keyword=肯德基')
        assert '肯德基' in resp.data.decode('utf-8')
        assert '麦当劳' not in resp.data.decode('utf-8')


class TestBillPermissions:
    """权限测试"""

    def test_user_cannot_edit_others_bill(self, client):
        """普通用户不能修改他人账单"""
        # 管理员添加账单
        login(client)
        add_bill(client, 100, 'expense', '餐饮', '2024-06-01', 'admin 的记录')
        client.get('/logout')

        # 普通用户登录
        register(client, 'normal_user', '123456')
        login(client, 'normal_user', '123456')

        resp = client.post('/bills/edit/1', data={
            'amount': '999',
            'type': 'expense',
            'category': '娱乐',
            'record_date': '2024-06-01',
            'remark': 'hack',
        }, follow_redirects=True)
        assert '无权' in resp.data.decode('utf-8')

    def test_user_cannot_delete_others_bill(self, client):
        """普通用户不能删除他人账单"""
        login(client)
        add_bill(client, 100)
        client.get('/logout')

        register(client, 'user2', '123456')
        login(client, 'user2', '123456')

        resp = client.post('/bills/delete/1', follow_redirects=True)
        assert '无权' in resp.data.decode('utf-8')
