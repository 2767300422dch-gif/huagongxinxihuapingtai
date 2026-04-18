import json

from flask import redirect, render_template, session, url_for

from ..repositories.report_repository import fetch_report_summary


def _page_configs(hazard_payloads):
    return [
        {"rule": "/report/<int:report_id>/edit", "endpoint": "report_edit", "template": "report_edit.html", "current_page": 2},
        {"rule": "/report/<int:report_id>/team", "endpoint": "report_team", "template": "report_team.html", "current_page": 1},
        {"rule": "/report/<int:report_id>/property", "endpoint": "report_property", "template": "report_property.html", "current_page": 3},
        {"rule": "/report/<int:report_id>/layout", "endpoint": "report_layout", "template": "report_layout.html", "current_page": 4},
        {"rule": "/report/<int:report_id>/buildings", "endpoint": "report_buildings", "template": "report_buildings.html", "current_page": 5},
        {"rule": "/report/<int:report_id>/equipment/select", "endpoint": "report_equipment_select", "template": "report_equipment_select.html", "current_page": 6},
        {"rule": "/report/<int:report_id>/equipment/detail", "endpoint": "report_equipment_detail", "template": "report_equipment_detail.html", "current_page": 7},
        {"rule": "/report/<int:report_id>/safety/org", "endpoint": "report_safety_org", "template": "report_safety_org.html", "current_page": 8},
        {"rule": "/report/<int:report_id>/safety/manage", "endpoint": "report_safety_manage", "template": "report_safety_manage.html", "current_page": 9},
        {"rule": "/report/<int:report_id>/property/cert", "endpoint": "report_property_cert", "template": "report_property_cert.html", "current_page": 10},
        {"rule": "/report/<int:report_id>/property/rules", "endpoint": "report_property_rules", "template": "report_property_rules.html", "current_page": 11},
        {"rule": "/report/<int:report_id>/property/rules/more", "endpoint": "report_property_rules_more", "template": "report_property_rules_more.html", "current_page": 12},
        {"rule": "/report/<int:report_id>/public/facilities", "endpoint": "report_public_facilities", "template": "report_public_facilities.html", "current_page": 13},
        {"rule": "/report/<int:report_id>/job/overview", "endpoint": "report_job_overview", "template": "report_job_overview.html", "current_page": 15},
        {"rule": "/report/<int:report_id>/work/units", "endpoint": "report_work_units", "template": "report_work_units.html", "current_page": 14},
        {"rule": "/report/<int:report_id>/hazard/method", "endpoint": "report_hazard_method", "template": "report_hazard_method.html", "current_page": 16},
        {
            "rule": "/report/<int:report_id>/hazard/major",
            "endpoint": "report_hazard_major",
            "template": "report_hazard_major.html",
            "current_page": 17,
            "context_key": "hazard_major_rows",
            "payload_key": "major",
        },
        {
            "rule": "/report/<int:report_id>/hazard/base",
            "endpoint": "report_hazard_base",
            "template": "report_hazard_base.html",
            "current_page": 18,
            "context_key": "hazard_base_rows",
            "payload_key": "base",
        },
        {
            "rule": "/report/<int:report_id>/hazard/office",
            "endpoint": "report_hazard_office",
            "template": "report_hazard_office.html",
            "current_page": 19,
            "context_key": "hazard_rows",
            "payload_key": "office",
        },
        {
            "rule": "/report/<int:report_id>/hazard/canteen",
            "endpoint": "report_hazard_canteen",
            "template": "report_hazard_canteen.html",
            "current_page": 20,
            "context_key": "hazard_rows",
            "payload_key": "canteen",
        },
        {
            "rule": "/report/<int:report_id>/hazard/utility",
            "endpoint": "report_hazard_utility",
            "template": "report_hazard_utility.html",
            "current_page": 21,
            "context_key": "hazard_rows",
            "payload_key": "utility",
        },
        {
            "rule": "/report/<int:report_id>/hazard/jha/office",
            "endpoint": "report_hazard_jha_office",
            "template": "report_hazard_jha_office.html",
            "current_page": 22,
            "context_key": "hazard_rows",
            "payload_key": "jha_office",
        },
        {
            "rule": "/report/<int:report_id>/hazard/jha/canteen",
            "endpoint": "report_hazard_jha_canteen",
            "template": "report_hazard_jha_canteen.html",
            "current_page": 23,
            "context_key": "hazard_rows",
            "payload_key": "jha_canteen",
        },
    ]


def register_report_page_routes(blueprint, *, login_required, build_page_flow, page_flow, hazard_payloads):
    def report_page_redirect(report_id, page_no):
        for page in page_flow:
            if page["no"] == page_no:
                return redirect(url_for(f"risk_report.{page['route']}", report_id=report_id))
        return "Page not found", 404

    blueprint.add_url_rule(
        "/report/<int:report_id>/page/<int:page_no>",
        endpoint="report_page_redirect",
        view_func=login_required(report_page_redirect),
    )

    for config in _page_configs(hazard_payloads):
        def _view(report_id, route_config=config):
            report = fetch_report_summary(report_id, session["user_id"])
            if not report:
                return "Report not found or no permission", 403

            context = {
                "report": report,
                "page_flow": build_page_flow(report_id),
                "current_page": route_config["current_page"],
            }
            context_key = route_config.get("context_key")
            payload_key = route_config.get("payload_key")
            if context_key and payload_key:
                context[context_key] = json.dumps(hazard_payloads[payload_key], ensure_ascii=False)

            return render_template(route_config["template"], **context)

        blueprint.add_url_rule(
            config["rule"],
            endpoint=config["endpoint"],
            view_func=login_required(_view),
        )
