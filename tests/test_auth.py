"""认证模块测试 — 注册、登录、退出、修改密码"""

from tests.conftest import login, register


class TestRegister:
    """用户注册测试"""

    def test_register_success(self, client):
        """正常注册"""
        resp = register(client, 'newuser', '123456')
        assert resp.status_code == 200
        assert '注册成功' in resp.data.decode('utf-8')

    def test_register_username_too_short(self, client):
        """用户名过短（<3位）"""
        resp = register(client, 'ab', '123456')
        assert '用户名长度需为 3~20 位' in resp.data.decode('utf-8')

    def test_register_username_too_long(self, client):
        """用户名过长（>20位）"""
        resp = register(client, 'a' * 21, '123456')
        assert '用户名长度需为 3~20 位' in resp.data.decode('utf-8')

    def test_register_password_too_short(self, client):
        """密码过短（<6位）"""
        resp = register(client, 'validuser', '12345')
        assert '密码长度需为 6~20 位' in resp.data.decode('utf-8')

    def test_register_password_too_long(self, client):
        """密码过长（>20位）"""
        resp = register(client, 'validuser', '1' * 21)
        assert '密码长度需为 6~20 位' in resp.data.decode('utf-8')

    def test_register_password_mismatch(self, client):
        """两次密码不一致"""
        resp = register(client, 'validuser', '123456', confirm='654321')
        assert '两次输入的密码不一致' in resp.data.decode('utf-8')

    def test_register_duplicate_username(self, client):
        """重复用户名"""
        register(client, 'dupuser', '123456')
        resp = register(client, 'dupuser', '123456')
        assert '用户名已被注册' in resp.data.decode('utf-8')


class TestLogin:
    """用户登录测试"""

    def test_login_success(self, client):
        """正常登录"""
        resp = login(client)
        assert resp.status_code == 200
        assert '欢迎回来' in resp.data.decode('utf-8')

    def test_login_wrong_password(self, client):
        """密码错误"""
        resp = login(client, 'admin', 'wrongpass')
        assert '用户名或密码错误' in resp.data.decode('utf-8')

    def test_login_nonexistent_user(self, client):
        """不存在的用户"""
        resp = login(client, 'nobody', '123456')
        assert '用户名或密码错误' in resp.data.decode('utf-8')

    def test_logout(self, client):
        """退出登录"""
        login(client)
        resp = client.get('/logout', follow_redirects=True)
        assert '已退出登录' in resp.data.decode('utf-8')


class TestProfile:
    """个人资料修改测试"""

    def test_change_password_success(self, client):
        """正常修改密码"""
        register(client, 'passuser', '123456')
        login(client, 'passuser', '123456')

        resp = client.post('/profile', data={
            'old_password': '123456',
            'new_password': '654321',
            'confirm': '654321',
        }, follow_redirects=True)
        assert '密码修改成功' in resp.data.decode('utf-8')

        # 验证新密码可登录
        client.get('/logout')
        resp = login(client, 'passuser', '654321')
        assert '欢迎回来' in resp.data.decode('utf-8')

    def test_change_password_wrong_old(self, client):
        """旧密码错误"""
        register(client, 'pwuser', '123456')
        login(client, 'pwuser', '123456')

        resp = client.post('/profile', data={
            'old_password': 'wrongold',
            'new_password': '654321',
            'confirm': '654321',
        }, follow_redirects=True)
        assert '原密码不正确' in resp.data.decode('utf-8')
