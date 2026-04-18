# 角色与账号定稿

- 定稿日期：2026-04-08
- 适用范围：`huagongxinxihuapingtai`
- 本版结论：
  采用截图中的 `21` 个初始化账号。
  对应平台侧 `16` 类核心角色编码。
  密码全部改为随机且互不相同，统一满足“6-10 位、仅数字和字母、且必须同时包含数字和字母”。

## 一、16 类核心角色

| 序号 | 角色编码 | 角色名称 | 分组 | 数据范围/说明 |
| --- | --- | --- | --- | --- |
| 1 | `platform_super_admin` | 平台超级管理员 | 平台管理 | 全局最高权限 |
| 2 | `platform_sys_admin` | 平台系统管理员 | 平台管理 | 平台配置、模块维护、系统管理 |
| 3 | `platform_ops_admin` | 平台运营管理员 | 平台管理 | 套餐、交付、客户运营管理 |
| 4 | `permission_admin` | 权限管理员 | 平台管理 | 用户、角色、组织、授权矩阵管理 |
| 5 | `audit_admin` | 审计管理员 | 平台管理 | 日志、审计、行为追踪管理 |
| 6 | `external_personal_user` | 外部个人用户 | 外部主体 | 个人访问与开放能力入口 |
| 7 | `enterprise_admin` | 企业管理员 | 企业主体 | 企业主账号、成员授权、企业级功能管理 |
| 8 | `enterprise_member` | 企业成员 | 企业主体 | 企业内部普通使用人员 |
| 9 | `government_regulator` | 政府监管员 | 政府主体 | 查看辖区监管结果与监管视图 |
| 10 | `government_analyst` | 政府分析人员 | 政府主体 | 监管分析、统计与报告输出 |
| 11 | `company_executive` | 公司高层 | 内部员工 | 综合统计与经营/业务汇总 |
| 12 | `project_manager` | 项目经理 | 内部员工 | 项目数据与报告管理 |
| 13 | `administrative_staff` | 行政人员 | 内部员工 | 合同、行政与内部资料管理 |
| 14 | `financial_staff` | 财务人员 | 内部员工 | 财务、合同与运营结算查看 |
| 15 | `inspection_teacher` | 检查老师 | 内部员工 | 检查报告录入、维护与部分查看 |
| 16 | `intern_staff` | 实习人员 | 内部员工 | 低权限辅助使用角色 |

## 二、21 个初始化账号落位

| 序号 | 分类 | 姓名 | 角色编码 | 用户类型 | 所属组织 | 说明 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 平台超级管理员 | Dch | `platform_super_admin` | `platform_admin` | 华工平台运营中心 | 保留截图账号 |
| 2 | 平台系统管理员 | 叶国斌 | `platform_sys_admin` | `platform_admin` | 华工平台运营中心 | 保留截图账号 |
| 3 | 平台系统管理员 | 杜崇瀚 | `platform_sys_admin` | `platform_admin` | 华工平台运营中心 | 保留截图账号 |
| 4 | 平台运营管理员 | Xxx1 | `platform_ops_admin` | `platform_admin` | 华工平台运营中心 | 新增定稿账号 |
| 5 | 权限管理员 | Xxx2 | `permission_admin` | `platform_admin` | 华工平台运营中心 | 新增定稿账号 |
| 6 | 审计管理员 | Xxx3 | `audit_admin` | `platform_admin` | 华工平台运营中心 | 新增定稿账号 |
| 7 | 外部个人用户 | Xxx4 | `external_personal_user` | `personal` | 外部个人用户池 | 个人访问账号 |
| 8 | 企业管理人员 | Xxx5 | `enterprise_admin` | `enterprise` | 华工演示企业 | 企业主账号 |
| 9 | 企业人员1 | Xxx6 | `enterprise_member` | `enterprise` | 华工演示企业 | 企业成员账号 |
| 10 | 企业人员2 | Xxx7 | `enterprise_member` | `enterprise` | 华工演示企业 | 企业成员账号 |
| 11 | 政府人员1 | Xxx8 | `government_regulator` | `government` | 松江监管部门 | 监管视角账号 |
| 12 | 政府人员2 | Xxx9 | `government_analyst` | `government` | 松江监管部门 | 分析视角账号 |
| 13 | 公司高层 | Xxx10 | `company_executive` | `internal` | 华工内部项目组 | 内部高层视角 |
| 14 | 项目经理1 | 冯怡 | `project_manager` | `internal` | 华工内部项目组 | 项目经理账号 |
| 15 | 项目经理2 | Xxx11 | `project_manager` | `internal` | 华工内部项目组 | 项目经理账号 |
| 16 | 行政人员 | 王鸣浩 | `administrative_staff` | `internal` | 华工内部项目组 | 行政岗位账号 |
| 17 | 财务人员 | Xxx12 | `financial_staff` | `internal` | 华工内部项目组 | 财务岗位账号 |
| 18 | 检查老师1 | 王彬 | `inspection_teacher` | `internal` | 华工内部项目组 | 检查老师账号 |
| 19 | 检查老师2 | 陆叶青 | `inspection_teacher` | `internal` | 华工内部项目组 | 检查老师账号 |
| 20 | 检查老师3 | Xxx13 | `inspection_teacher` | `internal` | 华工内部项目组 | 检查老师账号 |
| 21 | 实习人员 | Xxx14 | `intern_staff` | `internal` | 华工内部项目组 | 低权限辅助账号 |

## 三、初始化说明

1. `database/mysql/13_seed_test_accounts.sql` 已按本版 21 账号重写。
2. `database/mysql/99_all.sql` 已纳入 `13_seed_test_accounts.sql`，执行总入口即可落下这版账号矩阵。
3. 明文密码清单见 `database/test_accounts_20260408.md` 与 `database/test_accounts_20260408.csv`。
