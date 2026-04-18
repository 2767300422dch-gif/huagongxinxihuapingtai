# 项目计划书数据库表格整理

来源文档：`C:\Users\DCH\Desktop\企业级平台项目计划书20260323.docx`

整理时间：`2026-04-06`

说明：

- 本文件根据计划书正文中的内嵌表格整理，不是来自外部 Excel 附件。
- 当前 `huagongxinxihuapingtai` 项目目录原本为空，本文件已保存到项目目录下，后续数据库设计文件也可以继续统一放在 `database/` 目录。
- 计划书中的数据库表格目前能覆盖大部分业务域，但“智能报告域”只有总表中的关键表名，没有看到单独的完整明细表，后续需要我们补全。

## 1. 总体分域与预计表数量

| 模块 | 预计表数量 | 关键表 | 主要作用 | 建设优先级 |
| --- | --- | --- | --- | --- |
| 平台基础与权限域 | 10 | `sys_users` `sys_organizations` `sys_roles` `sys_menus` `sys_permissions` | 建立用户、组织、角色、菜单、权限体系，解决“谁能进、能看什么、能做什么” | 最高 |
| 平台公共支撑域 | 6 | `sys_files` `sys_messages` `sys_operation_logs` `sys_login_logs` `sys_audit_logs` | 提供文件、消息、日志、审计等全平台公共能力 | 最高 |
| 平台运营与收费域 | 8 | `ops_packages` `ops_features` `ops_subscriptions` `ops_orders` `ops_payments` | 支撑套餐、授权、订单、支付、下载控制、到期提醒 | 高 |
| 安全画像域 | 8 | `portrait_models` `portrait_indices` `portrait_tasks` `portrait_results` `portrait_reports` | 支撑企业画像、政府监管画像、评分计算和画像报告输出 | 最高 |
| 智能报告域 | 5 | `risk_report_templates` `risk_report_tasks` `risk_report_ai_results` `risk_report_outputs` | 支撑园区/工贸/化工等风险管控报告生成与输出 | 高 |
| 合同管理域 | 7 | `contract_records` `contract_amount_details` `contract_files` `contract_reminders` `contract_ai_results` | 支撑合同台账、金额拆分、提醒、续签跟进和 AI 梳理 | 高 |
| 检查报告域 | 6 | `inspect_reports` `inspect_analysis_results` `inspect_portrait_links` `inspect_summaries` | 支撑检查报告上传、分析、画像联动和阶段总结 | 最高 |

## 2. 分阶段建设顺序

| 阶段 | 建设内容 | 说明 |
| --- | --- | --- |
| 第一阶段 | 平台基础与权限域 | 用户、组织、角色、菜单、权限 |
| 第二阶段 | 平台公共支撑域 | 再补文件、消息、日志、审计 |
| 第三阶段 | 平台运营与收费域 | 再补套餐、授权、订单、支付、下载控制 |
| 第四阶段 | 核心业务域 | 先做安全画像、检查报告、合同管理、智能报告 |

## 3. 平台基础与权限域

| 表名 | 中文名 | 作用 |
| --- | --- | --- |
| `sys_users` | 用户表 | 存所有登录账号 |
| `sys_organizations` | 组织表 | 存企业、政府、部门、项目部 |
| `sys_user_org_relations` | 用户组织关系表 | 解决“某人属于哪个组织” |
| `sys_roles` | 角色表 | 企业管理员、项目经理、行政人员等 |
| `sys_menus` | 菜单表 | 左侧菜单、页面入口 |
| `sys_permissions` | 权限点表 | 查看、新增、编辑、删除、导出等操作权限 |
| `sys_user_roles` | 用户角色表 | 解决“某人在某组织下是什么角色” |

## 4. 平台公共支撑域

| 表名 | 中文名 | 作用 |
| --- | --- | --- |
| `sys_files` | 文件主表 | 所有上传文件统一走这里 |
| `sys_messages` | 消息表 | 站内消息、提醒、待办 |
| `sys_dict_items` | 字典表 | 状态、类型、行业、支付方式等统一值 |
| `sys_operation_logs` | 操作日志表 | 记录谁做了什么 |
| `sys_login_logs` | 登录日志表 | 登录审计 |
| `sys_audit_logs` | 审计日志表 | 关键行为审计 |

## 5. 平台运营与收费域

| 表名 | 中文名 | 作用 |
| --- | --- | --- |
| `ops_packages` | 套餐表 | 免费版、基础版、企业版、政府版 |
| `ops_features` | 功能项表 | 哪些功能可以单独授权 |
| `ops_package_features` | 套餐功能映射表 | 某套餐包含哪些功能 |
| `ops_subscriptions` | 服务授权表 | 某用户/组织开通了什么服务 |
| `ops_orders` | 订单表 | 购买记录 |
| `ops_payments` | 支付记录表 | 支付流水 |
| `ops_download_auths` | 下载授权表 | 谁可以下载哪个报告 |

## 6. 安全画像域

| 表名 | 中文名 | 作用 |
| --- | --- | --- |
| `portrait_models` | 画像模型表 | 管理画像算法模型和版本 |
| `portrait_indices` | 画像指标表 | 管理画像指标项 |
| `portrait_model_indices` | 模型指标映射表 | 哪个模型用哪些指标、权重是多少 |
| `portrait_tasks` | 画像任务表 | 一次画像判定就是一条任务 |
| `portrait_task_inputs` | 画像任务输入表 | 存原始输入数据 |
| `portrait_results` | 画像结果表 | 最终分数、等级、总结 |
| `portrait_result_details` | 画像结果明细表 | 各指标详细得分 |

补充：

- 计划书总表中还出现了 `portrait_reports`，但单独明细表里没有完整展开。
- 这说明画像域最终实际表数应大于当前明细表展示数量，后续建表时要把“报告输出”和“下载授权关系”补齐。

## 7. 智能报告域

计划书总表给出的关键表如下：

| 表名 | 说明 |
| --- | --- |
| `risk_report_templates` | 报告模板表 |
| `risk_report_tasks` | 报告任务表 |
| `risk_report_ai_results` | AI 生成结果表 |
| `risk_report_outputs` | 最终输出表 |

补充：

- 总表写的是“预计 5 张表”，但正文表格里没有看到独立完整清单。
- 按计划书正文的业务描述，后续大概率还需要补至少一类“报告输入参数表”或“报告版本/快照表”。

## 8. 合同管理域

| 表名 | 中文名 | 作用 |
| --- | --- | --- |
| `contract_records` | 合同主表 | 合同基础信息 |
| `contract_amount_details` | 合同金额明细表 | 按年度拆分金额 |
| `contract_files` | 合同文件关联表 | 合同附件和电子版 |
| `contract_reminders` | 合同提醒表 | 到期提醒、预警 |
| `contract_renewal_tracks` | 合同续签跟进表 | 续签过程记录 |
| `contract_ai_tasks` | 合同 AI 任务表 | 一次梳理任务 |
| `contract_ai_results` | 合同 AI 结果表 | 摘要、条款提取、风险提示 |

## 9. 检查报告域

| 表名 | 中文名 | 作用 |
| --- | --- | --- |
| `inspect_reports` | 检查报告主表 | 一份检查报告的基本信息 |
| `inspect_report_files` | 检查报告文件表 | 报告附件 |
| `inspect_analysis_tasks` | 检查报告分析任务表 | AI 分析任务 |
| `inspect_analysis_results` | 检查报告分析结果表 | 问题提取、风险分类、摘要 |
| `inspect_portrait_links` | 检查报告画像联动表 | 报告和画像任务的关系 |
| `inspect_summaries` | 检查总结表 | 日报、周报、月报、阶段总结 |

## 10. 知识与培训域

| 表名 | 中文名 | 作用 |
| --- | --- | --- |
| `learn_courses` | 课程资源表 | 微课堂课程主体 |
| `learn_categories` | 课程分类表 | 分类树 |
| `learn_links` | 外链资源表 | 低代码页面、外部链接 |
| `learn_access_logs` | 访问日志表 | 谁访问了什么内容 |

## 11. 当前结论

从计划书现有表格看，数据库设计主线已经比较清晰：

1. 先做平台底座，再做运营授权，再做业务域。
2. 权限核心不是单一角色，而是用户、组织、角色、数据范围、套餐授权一起控制。
3. AI 场景已经明确要求“任务表 + 结果表 + 版本/快照分层”。
4. 当前最适合先落地的是：`sys_*`、`ops_*`、`portrait_*`、`inspect_*` 这四组。
5. 智能报告域和画像报告输出域的明细表结构还不够完整，后续需要我们补设计。
