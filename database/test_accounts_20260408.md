# 平台初始化账号矩阵

- 生成日期：2026-04-08
- 账号数量：`21`
- 密码规则：`6-10` 位，仅数字和字母，且必须同时包含数字和字母
- 导入方式：执行 `database/mysql/99_all.sql` 即可一并导入本版账号
- 风控说明：进入风控模块后，会按当前平台账号自动绑定到旧兼容 `users` 表

| 序号 | 分类 | 姓名 | 手机号 | 密码 | 角色编码 | 用户类型 | 所属组织 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 平台超级管理员 | Dch | 12345678910 | Dch82kQ | `platform_super_admin` | `platform_admin` | 华工平台运营中心 |
| 2 | 平台系统管理员 | 叶国斌 | 15317676908 | Gb49mNp | `platform_sys_admin` | `platform_admin` | 华工平台运营中心 |
| 3 | 平台系统管理员 | 杜崇瀚 | 15169160920 | Ch73qRs | `platform_sys_admin` | `platform_admin` | 华工平台运营中心 |
| 4 | 平台运营管理员 | Xxx1 | 15320861011 | Op61vXa | `platform_ops_admin` | `platform_admin` | 华工平台运营中心 |
| 5 | 权限管理员 | Xxx2 | 15320861012 | Pm48tZb | `permission_admin` | `platform_admin` | 华工平台运营中心 |
| 6 | 审计管理员 | Xxx3 | 15320861013 | Au57nLc | `audit_admin` | `platform_admin` | 华工平台运营中心 |
| 7 | 外部个人用户 | Xxx4 | 15320861014 | Ep64rKd | `external_personal_user` | `personal` | 外部个人用户池 |
| 8 | 企业管理人员 | Xxx5 | 15320861015 | Ea83wMf | `enterprise_admin` | `enterprise` | 华工演示企业 |
| 9 | 企业人员1 | Xxx6 | 15320861016 | Em26yQp | `enterprise_member` | `enterprise` | 华工演示企业 |
| 10 | 企业人员2 | Xxx7 | 15320861017 | Em71uHs | `enterprise_member` | `enterprise` | 华工演示企业 |
| 11 | 政府人员1 | Xxx8 | 15320861018 | Gr54jWt | `government_regulator` | `government` | 松江监管部门 |
| 12 | 政府人员2 | Xxx9 | 15320861019 | Ga68pNc | `government_analyst` | `government` | 松江监管部门 |
| 13 | 公司高层 | Xxx10 | 15320861020 | Ce42xVr | `company_executive` | `internal` | 华工内部项目组 |
| 14 | 项目经理1 | 冯怡 | 15320861021 | Pm79kLd | `project_manager` | `internal` | 华工内部项目组 |
| 15 | 项目经理2 | Xxx11 | 15320861022 | Pm35sQg | `project_manager` | `internal` | 华工内部项目组 |
| 16 | 行政人员 | 王鸣浩 | 15320861023 | Ad58hTy | `administrative_staff` | `internal` | 华工内部项目组 |
| 17 | 财务人员 | Xxx12 | 15320861024 | Fi63mZa | `financial_staff` | `internal` | 华工内部项目组 |
| 18 | 检查老师1 | 王彬 | 15320861025 | It47qXe | `inspection_teacher` | `internal` | 华工内部项目组 |
| 19 | 检查老师2 | 陆叶青 | 15320861026 | It82nRb | `inspection_teacher` | `internal` | 华工内部项目组 |
| 20 | 检查老师3 | Xxx13 | 15320861027 | It59vKu | `inspection_teacher` | `internal` | 华工内部项目组 |
| 21 | 实习人员 | Xxx14 | 15320861028 | In36pJm | `intern_staff` | `internal` | 华工内部项目组 |
