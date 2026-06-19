# 个人记账管理系统

基于 Flask + MySQL + Bootstrap + ECharts 的小型信息管理系统，用于软件工程课程实验。

---

## 目录

1. [快速开始](#快速开始)
2. [功能结构图](#功能结构图)
3. [系统用例图](#系统用例图)
4. [数据库 ER 图](#数据库-er-图)
5. [页面流程图](#页面流程图)
6. [接口说明文档](#接口说明文档)
7. [项目结构](#项目结构)
8. [测试](#测试)

---

## 快速开始

### 环境要求

- Python 3.10+
- MySQL 5.7+（可选，默认使用 SQLite）

### 安装与运行

```bash
# 1. 进入项目目录
cd zidonghua_lab

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动应用（默认 SQLite 模式）
python app.py

# 4. 浏览器访问
open http://127.0.0.1:5000
```

### 使用 MySQL（可选）

```bash
# 1. 先执行建表脚本
mysql -u root -p < database/schema.sql

# 2. 通过环境变量指定连接
set DATABASE_URL=mysql+pymysql://root:password@localhost:3306/accounting_db?charset=utf8mb4
python app.py
```

### 测试账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 普通用户 | 自行注册 | — |

---

## 功能结构图

```
个人记账管理系统
│
├── 1. 用户模块
│   ├── 1.1 用户注册
│   │   ├── 用户名校验（3~20位、唯一）
│   │   ├── 密码校验（6~20位）
│   │   └── 两次密码一致性检查
│   ├── 1.2 用户登录
│   │   ├── 用户名密码验证
│   │   ├── Session 状态保持
│   │   └── "记住我"功能
│   ├── 1.3 个人资料
│   │   └── 修改密码
│   └── 1.4 退出登录
│
├── 2. 收支记录管理模块
│   ├── 2.1 新增记录（收入/支出）
│   ├── 2.2 查看记录列表
│   │   ├── 按类型筛选（收入/支出）
│   │   ├── 按类别筛选
│   │   ├── 按日期范围筛选
│   │   └── 按关键词搜索
│   ├── 2.3 修改记录
│   └── 2.4 删除记录
│
├── 3. 统计分析模块
│   ├── 3.1 仪表盘概览
│   │   ├── 总收入/总支出/结余
│   │   ├── 记录总数
│   │   └── 日均支出
│   ├── 3.2 图表展示（ECharts）
│   │   ├── 支出分类饼图
│   │   └── 近7日收支柱状图
│   └── 3.3 详细统计页
│       ├── 收入分类饼图
│       ├── 支出分类饼图
│       └── 近7日趋势柱状图
│
├── 4. 权限管理模块
│   ├── 4.1 普通用户权限
│   │   └── 只能操作自己的数据
│   └── 4.2 管理员权限
│       ├── 查看所有用户
│       ├── 修改用户角色
│       ├── 查看所有记录
│       ├── 修改任意记录
│       └── 删除任意记录
│
└── 5. 管理员后台模块
    ├── 5.1 用户管理
    │   └── 查看用户列表、切换角色
    └── 5.2 全局账单
        └── 查看所有用户收支记录
```

---

## 系统用例图

```
                         ┌──────────────────────────────────┐
                         │      个人记账管理系统            │
                         │                                  │
    ┌─────────┐         │  ┌─────────────────────────┐     │
    │         │  注册     │  │                         │     │
    │         │─────────▶│  │     <<包含>>            │     │
    │         │  登录     │  │  用户注册 ──── 密码校验  │     │
    │ 普通用户 │─────────▶│  │                         │     │
    │         │  新增记录 │  │  用户登录 ──── Session管理│     │
    │         │─────────▶│  │                         │     │
    │         │  查改删   │  │  修改密码               │     │
    │         │─────────▶│  │                         │     │
    │         │  看统计   │  │  新增收支记录            │     │
    │         │─────────▶│  │                         │     │
    └─────────┘         │  │  查看/筛选 收支记录       │     │
                         │  │                         │     │
    ┌─────────┐         │  │  修改收支记录            │     │
    │         │  登录     │  │                         │     │
    │ 管理员  │─────────▶│  │  删除收支记录            │     │
    │         │  管理用户 │  │                         │     │
    │         │─────────▶│  │  查看统计报表            │     │
    │         │  管理记录 │  │                         │     │
    │         │─────────▶│  │  用户管理 ──── 角色切换  │     │
    │         │  看全统计 │  │                         │     │
    │         │─────────▶│  │  全局账单管理            │     │
    └─────────┘         │  │                         │     │
                         │  └─────────────────────────┘     │
                         └──────────────────────────────────┘

角色权限矩阵：
                 普通用户    管理员
查看自己记录       ✓          ✓
新增记录           ✓          ✓
修改自己记录       ✓          ✓
删除自己记录       ✓          ✓
修改他人记录       ✗          ✓
删除他人记录       ✗          ✓
查看全部记录       ✗          ✓
用户管理           ✗          ✓
```

---

## 数据库 ER 图

```
┌─────────────────────────────────┐
│            users                │
├─────────────────────────────────┤
│ PK │ id          INT (AUTO)    │
│ UK │ username    VARCHAR(20)   │
│    │ password_hash VARCHAR(256)│
│    │ role        VARCHAR(20)   │◄── 'user' / 'admin'
│    │ create_time DATETIME      │
└────────────┬────────────────────┘
             │ 1
             │
             │ has many
             │
             ▼ N
┌─────────────────────────────────┐
│            bills                │
├─────────────────────────────────┤
│ PK │ id          INT (AUTO)    │
│ FK │ user_id     INT           │──► users(id) ON DELETE CASCADE
│    │ type        VARCHAR(10)   │◄── 'income' / 'expense'
│    │ category    VARCHAR(50)   │
│    │ amount      DOUBLE        │
│    │ record_date DATE          │
│    │ remark      VARCHAR(200)  │
│    │ create_time DATETIME      │
│    │                           │
│ IDX│ idx_user_id               │
│ IDX│ idx_type                  │
│ IDX│ idx_category              │
│ IDX│ idx_record_date           │
└─────────────────────────────────┘

关系说明：
  users 1 ──── N bills
  一个用户可以有多条收支记录
  删除用户时级联删除其所有记录 (ON DELETE CASCADE)
```

---

## 页面流程图

```
                    ┌──────────┐
                    │  启动应用  │
                    └────┬─────┘
                         │
                    ┌────▼─────┐
               ┌───▶│  登录页   │◄──────────┐
               │    └────┬─────┘            │
               │         │                  │
               │    ┌────▼─────┐     ┌──────┴──────┐
               │    │  注册页   │     │   退出登录   │
               │    └──────────┘     └──────────────┘
               │         │                  ▲
               │   注册成功跳转              │
               │         │                  │
               │         ▼                  │
               │    ┌─────────┐            │
               └───▶│  登录成功 │────────────┘
                    └────┬────┘
                         │
          ┌──────────────┼──────────────┐
          │              │              │
          ▼              ▼              ▼
   ┌──────────┐  ┌──────────┐  ┌──────────────┐
   │ 仪表盘    │  │收支记录管理│  │ 统计分析     │
   │(dashboard)│  │  (bills) │  │  (stats)    │
   └────┬─────┘  └────┬─────┘  └──────────────┘
        │              │
        │         ┌────┴─────┐
        │         │          │
        │         ▼          ▼
        │   ┌──────────┐ ┌──────────┐
        │   │ 新增记录  │ │ 编辑记录  │
        │   └──────────┘ └──────────┘
        │
        ▼ (管理员)
   ┌──────────────┐
   │  管理后台     │
   ├──────────────┤
   │ 用户管理      │
   │ 全部账单      │
   └──────────────┘

页面清单：
  1.  GET  /login         登录页
  2.  GET  /register      注册页
  3.  GET  /profile       个人资料（修改密码）
  4.  GET  /dashboard     仪表盘（统计概览 + 图表）
  5.  GET  /stats         统计分析页（独立图表页，可选入口）
  6.  GET  /bills         收支记录列表（含筛选）
  7.  GET  /bills/add     新增记录
  8.  GET  /bills/edit/N  编辑记录
  9.  GET  /admin/users   用户管理（管理员）
  10. GET  /admin/bills   全部账单（管理员）
  11.        /error        错误页面（通用）
```

---

## 接口说明文档

### 基础信息

- Base URL: `http://127.0.0.1:5000`
- Content-Type: `application/x-www-form-urlencoded` (form POST)
- Auth: Session Cookie (Flask-Login)
- API 返回格式: JSON (`/api/*`)

---

### 1. 用户认证接口

#### 1.1 注册

```
POST /register
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | 是 | 用户名，3~20位，唯一 |
| password | string | 是 | 密码，6~20位 |
| confirm | string | 是 | 确认密码，需与 password 一致 |

**成功**: 302 → `/login`，Flash "注册成功！请登录。"

**错误响应**（Flash 消息）:
| 状态 | 消息 |
|------|------|
| 400 | 用户名长度需为 3~20 位。 |
| 400 | 密码长度需为 6~20 位。 |
| 400 | 两次输入的密码不一致。 |
| 409 | 用户名已被注册。 |

#### 1.2 登录

```
POST /login
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | 是 | 用户名 |
| password | string | 是 | 密码 |
| remember | string | 否 | "on" 表示记住登录 |

**成功**: 302 → `/dashboard`，Flash "欢迎回来，{username}！"

**错误**: Flash "用户名或密码错误。"

#### 1.3 退出

```
GET /logout
```

**成功**: 302 → `/login`，Flash "已退出登录。"

#### 1.4 修改密码

```
POST /profile
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| old_password | string | 是 | 原密码 |
| new_password | string | 是 | 新密码，6~20位 |
| confirm | string | 是 | 确认新密码 |

---

### 2. 收支记录接口

#### 2.1 记录列表

```
GET /bills
```

| Query 参数 | 类型 | 必填 | 说明 |
|------------|------|------|------|
| type | string | 否 | income / expense |
| category | string | 否 | 类别名称 |
| date_from | string | 否 | 起始日期 YYYY-MM-DD |
| date_to | string | 否 | 截止日期 YYYY-MM-DD |
| keyword | string | 否 | 备注关键词搜索 |

**权限**: 普通用户仅看自己的，管理员看全部

#### 2.2 新增记录

```
POST /bills/add
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| type | string | 是 | income / expense |
| amount | float | 是 | 金额，必须 > 0 |
| category | string | 是 | 类别 |
| record_date | string | 是 | 日期 YYYY-MM-DD |
| remark | string | 否 | 备注 |

#### 2.3 修改记录

```
POST /bills/edit/<id>
```

参数同新增。**权限**: 只能修改自己的记录（管理员除外）。

#### 2.4 删除记录

```
POST /bills/delete/<id>
```

**权限**: 只能删除自己的记录（管理员除外）。

---

### 3. 管理员接口

#### 3.1 用户列表

```
GET /admin/users
```

**权限**: 管理员

#### 3.2 修改角色

```
POST /admin/users/<id>/role
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| role | string | 是 | user / admin |

#### 3.3 全部账单

```
GET /admin/bills
```

**权限**: 管理员

---

### 4. API 接口（JSON）

#### 4.1 分类统计

```
GET /api/chart/category
```

**响应示例**:
```json
{
  "income": {
    "labels": ["工资", "兼职"],
    "values": [5000.00, 800.00]
  },
  "expense": {
    "labels": ["餐饮", "交通", "购物"],
    "values": [1200.00, 300.00, 500.00]
  }
}
```

#### 4.2 趋势统计

```
GET /api/chart/trend
```

**响应示例**:
```json
{
  "labels": ["06-03", "06-04", "06-05", "06-06", "06-07", "06-08", "06-09"],
  "income": [0, 5000.0, 0, 0, 0, 0, 0],
  "expense": [120.0, 0, 45.0, 200.0, 0, 80.0, 30.0]
}
```

---

## 项目结构

```
zidonghua_lab/
├── app.py                     # 应用入口 + 工厂函数
├── config/
│   └── config.py              # 配置类（Dev/Test/Prod）
├── database/
│   └── schema.sql             # MySQL 建表 DDL
├── models/
│   ├── __init__.py            # db = SQLAlchemy() 实例
│   ├── user.py                # User 模型
│   └── bill.py                # Bill 模型（收入/支出）
├── routes/
│   ├── __init__.py            # Blueprint 注册
│   ├── auth.py                # /login, /register, /logout, /profile, /dashboard
│   ├── bill.py                # /bills CRUD
│   ├── admin.py               # /admin/* 管理后台
│   └── api.py                 # /api/chart/* JSON API
├── services/
│   ├── __init__.py
│   ├── auth_service.py        # 注册/登录/密码修改 业务逻辑
│   ├── bill_service.py        # 账单 CRUD + 权限校验
│   └── stats_service.py       # 统计聚合查询
├── templates/
│   ├── base.html              # 基板（导航栏 + ECharts CDN）
│   ├── login.html             # 登录页
│   ├── register.html          # 注册页
│   ├── profile.html           # 个人资料（修改密码）
│   ├── dashboard.html         # 仪表盘（统计卡片 + 饼图 + 柱状图）
│   ├── stats.html             # 独立统计分析页
│   ├── bills.html             # 收支记录列表（含筛选）
│   ├── bill_form.html         # 新增/编辑表单
│   ├── admin_users.html       # 用户管理（管理员）
│   ├── admin_bills.html       # 全部账单（管理员）
│   └── error.html             # 错误页面
├── static/
│   ├── css/style.css          # 自定义样式
│   └── js/app.js             # 通用脚本
├── tests/
│   ├── __init__.py
│   ├── conftest.py            # Fixtures（app, client, 辅助函数）
│   ├── test_auth.py           # 认证测试（注册、登录、修改密码）
│   ├── test_bill.py           # 账单测试（CRUD、筛选、权限）
│   └── test_admin.py          # 管理员测试（权限、API）
├── requirements.txt
└── README.md
```

### MVC 架构说明

```
用户请求
    │
    ▼
 routes/ (Controller)
    │  解析请求参数，调用 services
    │  返回模板渲染或重定向
    ▼
 services/ (Service/Business Logic)
    │  封装业务规则和权限校验
    │  调用 models 进行数据操作
    ▼
 models/ (Model)
    │  ORM 模型定义
    │  数据库表映射
    ▼
 Database (SQLite / MySQL)
```

---

## 测试

```bash
# 运行全部测试
python -m pytest tests/ -v

# 运行指定模块
python -m pytest tests/test_auth.py -v
python -m pytest tests/test_bill.py -v
python -m pytest tests/test_admin.py -v
```

### 测试覆盖

| 模块 | 测试数 | 覆盖内容 |
|------|--------|----------|
| test_auth | 11 | 注册（正常/短用户名/长用户名/短密码/长密码/不一致/重复）、登录（成功/密码错/用户不存在）、退出、改密（成功/旧密码错） |
| test_bill | 10 | 新增（支出/收入/无效金额）、编辑、删除、类型筛选、类别筛选、关键词筛选、权限（不能改他人/不能删他人） |
| test_admin | 7 | 管理员页面访问、用户角色修改、普通用户拒绝、仪表盘、API（分类/趋势） |
| **总计** | **28** | |
