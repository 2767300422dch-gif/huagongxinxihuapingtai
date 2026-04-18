# Module Integration Notes

Current strategy:

- the main platform site uses `templates/main/` and `static/main/`
- imported sub-systems stay under `modules/<module_name>/`
- each sub-system keeps its own templates, data files, and runtime code
- routing is mounted by `DispatcherMiddleware` in the root `app.py`

Current mounted module:

- `modules/anquanhuaxiang/`
- mounted path: `/portrait`
- `modules/risk_report_system/`
- mounted path: `/risk-report`
- `modules/contract_review/`
- mounted path: `/contract-review`
- `modules/micro_classroom/`
- mounted path: `/micro-classroom`
- `modules/training_agent_matrix/`
- mounted path: `/training-agent-matrix`

Why this structure:

- avoids template name collisions with the main site
- preserves original project file paths as much as possible
- keeps future module merges isolated and reversible
- allows each sub-system to keep its own `data/` and `templates/` directory

Important paths:

- main site templates: `templates/main/`
- main site static files: `static/main/`
- portrait templates: `modules/anquanhuaxiang/templates/`
- portrait data files: `modules/anquanhuaxiang/data/`
- portrait runtime entry: `modules/anquanhuaxiang/app.py`
- risk report runtime entry: `modules/risk_report_system/app.py`
- risk report uploads: `modules/risk_report_system/uploads/`
- risk report docx templates: `modules/risk_report_system/templates/docx/`
- contract review runtime entry: `modules/contract_review/app.py`
- micro classroom runtime entry: `modules/micro_classroom/app.py`
- training agent matrix runtime entry: `modules/training_agent_matrix/app.py`
- unified platform entry: `app.py`
