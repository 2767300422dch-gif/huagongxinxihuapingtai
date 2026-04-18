## 风控模块直连清理记录（2026-04-07）

本次处理目标：

- 去掉风控模块二次登录
- 统一从平台入口直接进入风控首页
- 清理旧风控模块独立用户账号

实际处理结果：

- 旧兼容表 `users` 中原有账号共 `202` 个
- 已删除旧账号 `202` 个
- 保留 `1` 个内部技术占位账号，用于承接历史项目和报告的外键归属
- `project.owner_id` 已统一迁移到该内部账号
- `report.created_by` 已统一迁移到该内部账号

说明：

- 本次没有删除平台主用户表 `sys_users`
- 风控模块入口改为平台直达，不再使用模块内登录页
- 历史完整库备份仍可参考 `database/imports/huagong_platform_after_migration_20260407.sql` 与 `database/imports/risk_system_dump_20260407.sql`
