from flask import Blueprint, Flask, render_template, request, jsonify, session, redirect, url_for, send_file
import datetime
import io
import json
import os
import re
from docxtpl import DocxTemplate, InlineImage
from docx import Document
from docx.shared import Mm, RGBColor, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from werkzeug.utils import secure_filename
from functools import wraps
import pymysql

from core.auth import clear_current_user_session, is_logged_in
from core.db import execute, execute_in_txn, get_conn, query_all, query_one

from .documents.exporters import build_docx_download_response, build_json_download_response
from .repositories.report_repository import (
    fetch_project_summary,
    fetch_report_content,
    fetch_report_personnel,
    fetch_report_summary,
    list_project_reports,
    list_product_reports,
)
from .routes.page_routes import register_report_page_routes
from .services.auth_bridge import (
    bind_owner_filter,
    bootstrap_platform_session,
    get_user_quota,
    query_owned_one,
)
from .storage import UPLOAD_DIR, ensure_report_upload_dir, resolve_upload_path

risk_report_bp = Blueprint("risk_report", __name__, template_folder="templates")


# ===== 鎶ュ憡瀛楁鐧藉悕鍗曪紙report_content锛?=====
REPORT_FIELD_KEYS = {
    "company_name",
    "credit_code",
    "registered_address",
    "actual_address",
    "legal_representative",
    "establish_date",
    "primary_principal",
    "business_term",
    "contact_person",
    "employee_count",
    "business_scope",
    "property_company_name",
    "property_credit_code",
    "property_registered_address",
    "property_actual_address",
    "property_legal_representative",
    "property_establish_date",
    "property_primary_principal",
    "property_business_term",
    "property_contact_person",
    "property_employee_count",
    "property_business_scope",
    "layout_east",
    "layout_south",
    "layout_west",
    "layout_north",
    "layout_traffic",
    "layout_image_1",
    "layout_image_2",
    "buildings_table",
    "equip_selected",
    "equip_fire",
    "equip_power",
    "equip_special",
    "equip_gas",
    "equip_safety",
    "equip_health",
    "equip_environment",
    "equip_security",
    "equip_road",
    "equip_parking",
    "company_safety_org_text",
    "company_safety_org_image",
    "company_cert_rows",
    "company_safety_text_1",
    "company_safety_text_2",
    "property_safety_org_text",
    "property_safety_org_image",
    "property_cert_rows",
    "property_safety_rules_text",
    "property_safety_rules_table",
    "property_safety_procedures_table",
    "property_safety_emergency_table",
    "public_power_text",
    "public_fire_text",
    "public_water_text",
    "public_lightning_text",
    "hazard_major_rows",
    "hazard_base_rows",
    "hazard_office_rows",
    "hazard_canteen_rows",
    "hazard_utility_rows",
    "work_unit_selected",
    "work_unit_base_right_selected",
    "work_unit_office_left_selected",
    "work_unit_office_left_custom",
    "work_unit_canteen_left_selected",
    "work_unit_utility_left_selected",
    "work_unit_tenant_left_selected",
    "job_activity_tables",
}

PAGE_FLOW = [
    {"no": 1, "code": "team", "title": "1 评估小组", "route": "report_team"},
    {"no": 2, "code": "basic", "title": "2.1 单位基本情况", "route": "report_edit"},
    {"no": 3, "code": "property", "title": "2.2 园区物业单位", "route": "report_property"},
    {"no": 4, "code": "layout", "title": "2.2.1 总平面布置", "route": "report_layout"},
    {"no": 5, "code": "buildings", "title": "2.3 主要构建筑", "route": "report_buildings"},
    {"no": 6, "code": "equip_select", "title": "2.4 设备设施（选择）", "route": "report_equipment_select"},
    {"no": 7, "code": "equip_detail", "title": "2.4 设备设施（填写）", "route": "report_equipment_detail"},
    {"no": 8, "code": "safety_org", "title": "2.5.1-2.5.2 公司安全组织机构/持证", "route": "report_safety_org"},
    {"no": 9, "code": "safety_manage", "title": "2.5.3-2.5.4 安全管理情况", "route": "report_safety_manage"},
    {"no": 10, "code": "property_cert", "title": "2.5.5 物业单位持证情况", "route": "report_property_cert"},
    {"no": 11, "code": "property_rules", "title": "2.5.6(1) 物业制度情况", "route": "report_property_rules"},
    {"no": 12, "code": "property_rules_more", "title": "2.5.6(2)(3) 规程与预案", "route": "report_property_rules_more"},
    {"no": 13, "code": "public_facilities", "title": "2.7 主要公共辅助设施", "route": "report_public_facilities"},
    {"no": 14, "code": "work_units", "title": "3.3 作业单元划分情况", "route": "report_work_units"},
    {"no": 15, "code": "job_overview", "title": "2.6 主要岗位及作业一览表", "route": "report_job_overview"},
    {"no": 16, "code": "hazard_method", "title": "表4.2-1 危险有害因素辨识方法选择", "route": "report_hazard_method"},
    {"no": 17, "code": "hazard_major", "title": "附件1 重大事故隐患辨识", "route": "report_hazard_major"},
    {"no": 18, "code": "hazard_base", "title": "附件2-1 基础管理危险有害因素辨识表", "route": "report_hazard_base"},
    {"no": 19, "code": "hazard_office", "title": "附件2-2 办公区域单元危险有害因素辨识表", "route": "report_hazard_office"},
    {"no": 20, "code": "hazard_canteen", "title": "附件2-3 食堂危险有害因素辨识表", "route": "report_hazard_canteen"},
    {"no": 21, "code": "hazard_utility", "title": "附件2-4 公用工程及辅助设施单元危险有害因素辨识表", "route": "report_hazard_utility"},
    {"no": 22, "code": "hazard_jha_office", "title": "附件3-1 办公区域单元危险有害因素辨识表（JHA法）", "route": "report_hazard_jha_office"},
    {"no": 23, "code": "hazard_jha_canteen", "title": "附件3-2 食堂单元危险有害因素辨识表（JHA法）", "route": "report_hazard_jha_canteen"},
]

def build_page_flow(report_id):
    return [
        {
            "no": p["no"],
            "title": p["title"],
            "url": url_for(f"risk_report.{p['route']}", report_id=report_id),
        }
        for p in PAGE_FLOW
    ]


def format_establish_date_cn(value):
    if not value:
        return ""
    try:
        parts = str(value).split("-")
        if len(parts) >= 3:
            y = parts[0]
            m = str(int(parts[1]))
            d = str(int(parts[2]))
            return f"{y}年{m}月{d}日"
    except Exception:
        return str(value)
    return str(value)

def build_layout_text(content):
    east = content.get("layout_east") or "____"
    south = content.get("layout_south") or "____"
    west = content.get("layout_west") or "____"
    north = content.get("layout_north") or "____"
    traffic = content.get("layout_traffic") or "____"
    return (
        f"\u56ed\u533a\u4e1c\u4e34{east}\uff0c"
        f"\u5357\u4fa7{south}\uff0c"
        f"\u897f\u4fa7{west}\uff0c"
        f"\u5317\u4fa7{north}\u3002"
        f"\u5468\u8fb9\u4ea4\u901a{traffic}\u3002"
        f"\u56ed\u533a\u5468\u8fb9\u60c5\u51b5\u793a\u610f\u56fe\u89c1\u56fe2.2-1\uff0c"
        f"\u5e73\u9762\u5e03\u7f6e\u8be6\u89c1\u56fe2.2-2\u3002"
    )


# ===== 1. 浜у搧鐧藉悕鍗?=====
DEFAULT_PRODUCT_CODE = "risk_control"
PRODUCT_TITLES = {
    "risk_control": "风险分级管控报告编制",
    "emergency_plan": "应急预案编制",
    "responsibility_list": "安全生产责任制清单编制",
    "management_system": "安全生产管理制度编制",
}
VALID_PRODUCTS = set(PRODUCT_TITLES)

# ===== 鍥哄畾閰嶇疆鍔犺浇锛堣〃鏍艰閰嶇疆/姒傝堪渚濇嵁锛?=====
def _load_hazard_rows():
    path = os.path.join(os.path.dirname(__file__), "data", "hazard_rows.json")
    rows = {"major": [], "base": [], "office": [], "canteen": [], "utility": []}
    try:
        with open(path, "r", encoding="utf-8") as f:
            loaded = json.load(f) or {}
        for key in rows:
            value = loaded.get(key)
            if isinstance(value, list):
                rows[key] = value
    except Exception:
        pass
    return rows


_HAZARD_ROWS = _load_hazard_rows()
HAZARD_MAJOR_ROWS = _HAZARD_ROWS["major"]
HAZARD_BASE_ROWS = _HAZARD_ROWS["base"]
HAZARD_OFFICE_ROWS = _HAZARD_ROWS["office"]
HAZARD_CANTEEN_ROWS = _HAZARD_ROWS["canteen"]
HAZARD_UTILITY_ROWS = _HAZARD_ROWS["utility"]

LEGACY_JHA_ROWS_DISABLED = """
HAZARD_JHA_OFFICE_ROWS = [
    {
        "id": 1,
        "activity": "鍔炲叕璁惧浣跨敤",
        "hazard": "210302 婕忕數\n210306 鐭矾\n220107 鏄撶噧鍥轰綋\n2301 鑷寸梾寰敓鐗?,
        "unsafe_behavior": "鍦ㄥ姙鍏鍐呰繚瑙勪娇鐢ㄥぇ鍔熺巼鐢靛櫒璁惧锛沑n鏈畾鏈熸鏌ユ紡鐢典繚鎶ゅ櫒绛夎缃殑瀹夊叏鏈夋晥鎬э紱\n鍏呯數璁惧鍏呮弧鐢靛悗鏈強鏃舵柇鐢碉紱\n涓嬬彮鏈皢鐢靛櫒鏂數锛沑n鏈畾鏈熸竻娲佺┖璋冨嚭椋庡彛锛沑n鎵撳嵃绾哥瓑鍙噧鐗╂湭濡ュ杽瀛樻斁澶勭悊銆?,
        "accident": "07 瑙︾數\n10 鐏伨\n29 鍏朵粬浜嬫晠",
        "cond": "office_basic",
    },
    {
        "id": 2,
        "activity": "鏃ュ父鍔炲叕",
        "hazard": "1101 璐熻嵎瓒呴檺\n2101 璁惧銆佽鏂姐€佸伐鍏枫€侀檮浠剁己闄穃n210799 鍏朵粬闈炵數绂昏緪灏刓n2301 鑷寸梾寰敓鐗?,
        "unsafe_behavior": "灏嗚绾稿垁绛夐攼鍒╃墿绛変贡涓贡鏀撅紱\n涓嶅綋浣跨敤瑁佺焊鍒€绛夐攼鍒╃墿锛沑n闀挎椂闂磋鐪嬫樉绀哄櫒涓嶄紤鎭紱\n绌鸿皟绂婚璋冭妭涓嶅綋锛沑n浜哄Э涓嶅锛沑n椋熺敤杩囨湡鍙樿川绛夋湁瀹冲仴搴烽鐗╋紱\n鏈強鏃跺鐞嗛鐗╂畫娓ｅ瀮鍦俱€?,
        "accident": "29 鍏朵粬浜嬫晠",
        "cond": "office_basic",
    },
    {
        "id": 3,
        "activity": "淇濇磥宸ヤ綔",
        "hazard": "120202 杩濈珷浣滀笟\n2102 闃叉姢缂洪櫡\n2103 鐢靛嵄瀹砛n2113 鏍囧織鏍囪瘑缂洪櫡\n220202 鐨偆鑵愯殌/鍒烘縺\n220203 涓ラ噸鐪兼崯浼?鐪煎埡婵€\n2301 鑷寸梾寰敓鐗‐n3101 瀹ゅ唴鍦伴潰婊?,
        "unsafe_behavior": "淇濇磥宸ヤ綔鏃舵湭娉ㄦ剰鍛ㄥ洿鐜锛沑n鎴村彛缃┿€佹鑳舵墜濂楃洿鎺ユ帴瑙︽竻娲佸墏銆佹秷姣掑墏绛夋棩鍖栧搧锛沑n鐨偆鐩存帴鎺ヨЕ鑴忔薄鍨冨溇銆佹竻娲佸墏銆佹秷姣掑墏绛夋棩鍖栧搧鍚庢湭鍙婃椂娓呮磥锛沑n娓呮磥鍓傘€佹秷姣掑墏绛夋棩鍖栧搧绋€閲婇厤姣斾笉褰擄紱\n宸ヤ綔鏃舵湭绌块槻婊戦瀷锛沑n婀挎粦鍦哄湴鏈缃绀虹墝锛沑n鐢ㄦ箍甯冩垨姘存竻娲佸甫鐢佃澶囥€?,
        "accident": "01 鐗╀綋鎵撳嚮\n07 瑙︾數\n29 鍏朵粬浜嬫晠",
        "cond": "office_cleaning",
    },
    {
        "id": 4,
        "activity": "鏇存崲鐓ф槑",
        "hazard": "120202 杩濈珷浣滀笟\n110502 杈ㄨ瘑閿欒\n2101 璁惧銆佽鏂姐€佸伐鍏枫€侀檮浠剁己闄穃n2103 鐢靛嵄瀹砛n3110 閲囧厜鐓ф槑涓嶈壇",
        "unsafe_behavior": "浣滀笟浜哄憳鏈粡鍩硅鍚堟牸鎸佽瘉涓婂矖浣滀笟锛沑n鏈鏌ヤ綔涓氬伐鍏风粷缂樻湁鏁堟€э紱\n鏈┛鎴寸粷缂橀瀷銆佺粷缂樻墜濂椼€佸畨鍏ㄥ附绛夊姵鍔ㄩ槻鎶ょ敤鍝侊紱\n鏈厤澶囧悎鏍肩櫥楂樺櫒鍏凤紱\n鏈殢鎰忔帴瑙﹀甫鐢甸儴浣嶏紱\n鏈纭灦璁句娇鐢ㄧ櫥楂樺櫒鍏凤紱\n浠庣櫥楂樺櫒鍏蜂笂涓嶆厧鎽旇惤銆?,
        "accident": "07 瑙︾數\n11 楂樺鍧犺惤\n29 鍏朵粬浜嬫晠",
        "cond": "always_if_office",
    },
    {
        "id": 5,
        "activity": "绉诲姩鐢靛櫒璁惧浣跨敤",
        "hazard": "2101 璁惧銆佽鏂姐€佸伐鍏枫€侀檮浠剁己闄穃n210302 婕忕數\n210306 鐭矾\n2109 鏄庣伀\n2113 鏍囧織鏍囪瘑缂洪櫡",
        "unsafe_behavior": "杩濊浣跨敤绉诲姩鐢靛櫒璁惧锛沑n鏈寜鎿嶄綔瑙勭▼浣跨敤锛沑n浣跨敤鍓嶆湭妫€鏌ヨ澶囩殑瀹屽ソ鎬с€?,
        "accident": "07 瑙︾數\n10 鐏伨\n29 鍏朵粬浜嬫晠",
        "cond": "office_electric",
    },
    {
        "id": 6,
        "activity": "鍔炲叕璁惧妫€缁翠慨",
        "hazard": "120202 杩濈珷浣滀笟\n210103 绋冲畾鎬у樊\n2102 闃叉姢缂洪櫡",
        "unsafe_behavior": "妫€淇汉鍛樻湭缁忓煿璁紱\n浣滀笟杩囩▼涓湭娉ㄦ剰鍛ㄥ洿鐜锛沑n杩濊浣跨敤宸ュ叿鍣ㄥ叿銆?,
        "accident": "01 鐗╀綋鎵撳嚮\n04 鏈烘浼ゅ\n29 鍏朵粬浜嬫晠",
        "cond": "always_if_office",
    },
    {
        "id": 7,
        "activity": "涔樺潗鐢垫",
        "hazard": "2101 璁惧銆佽鏂姐€佸伐鍏枫€侀檮浠剁己闄?,
        "unsafe_behavior": "瓒呴噸涔樺潗鐢垫锛沑n涓嶆枃鏄庝箻鍧愮數姊€?,
        "accident": "29 鍏朵粬浜嬫晠",
        "cond": "office_elevator",
    },
]

HAZARD_JHA_CANTEEN_ROWS = [
    {
        "id": 1,
        "activity": "涓€鑸淮淇綔涓?,
        "hazard": "2101 璁惧銆佽鏂姐€佸伐鍏枫€侀檮浠剁己闄穃n2103 鐢靛嵄瀹?,
        "unsafe_behavior": "鏈畾鏈熸鏌ユ紡鐢典繚鎶ゅ櫒绛夎缃殑瀹夊叏鏈夋晥鎬э紱\n浣跨敤鏃舵敞鎰忓姏涓嶉泦涓紱\n浣跨敤鍓嶆湭妫€鏌ヨ澶囩殑瀹屽ソ鎬с€?,
        "accident": "07 瑙︾數\n29 鍏朵粬浜嬫晠",
        "cond": "always_if_canteen",
    },
    {
        "id": 2,
        "activity": "鎵嬫寔鐢靛姩宸ュ叿浣跨敤",
        "hazard": "2101 璁惧銆佽鏂姐€佸伐鍏枫€侀檮浠剁己闄穃n210103 绋冲畾鎬у樊\n210107 澶栧舰缂洪櫡\n210108 澶栭湶杩愬姩浠禱n210302 婕忕數\n220107 鏄撶噧鍥轰綋",
        "unsafe_behavior": "鏈鑼冧娇鐢ㄧ數鍔ㄥ伐鍏凤紱\n浣跨敤鏃舵敞鎰忓姏涓嶉泦涓紱\n浣跨敤鍓嶆湭妫€鏌ヨ澶囩殑瀹屽ソ鎬э紱\n鏈畾鏈熸鏌ユ紡鐢典繚鎶ゅ櫒绛夎缃殑瀹夊叏鏈夋晥鎬э紱\n涓嶆厧琚捇澶寸瓑灏栭攼鐗╀激瀹筹紱\n鏈┛鎴撮槻鎶ら瀷銆佸畨鍏ㄥ附绛夊姵鍔ㄩ槻鎶ょ敤鍝侊紱\n閿傜數姹犻暱鏃堕棿澶勪簬楂樻俯鐜锛沑n閿傜數姹犺繃鍏呯數鎴栬鎸ゅ帇纰版挒銆?,
        "accident": "07 瑙︾數\n10 鐏伨\n29 鍏朵粬浜嬫晠",
        "cond": "always_if_canteen",
    },
    {
        "id": 3,
        "activity": "淇濇磥宸ヤ綔",
        "hazard": "120202 杩濈珷浣滀笟\n2102 闃叉姢缂洪櫡\n2103 鐢靛嵄瀹砛n2113 鏍囧織鏍囪瘑缂洪櫡\n220202 鐨偆鑵愯殌/鍒烘縺\n220203 涓ラ噸鐪兼崯浼?鐪煎埡婵€\n2301 鑷寸梾寰敓鐗‐n3101 瀹ゅ唴鍦伴潰婊?,
        "unsafe_behavior": "淇濇磥宸ヤ綔鏃舵湭娉ㄦ剰鍛ㄥ洿鐜锛沑n鎴村彛缃┿€佹鑳舵墜濂楃洿鎺ユ帴瑙︽竻娲佸墏銆佹秷姣掑墏绛夋棩鍖栧搧锛沑n鐨偆鐩存帴鎺ヨЕ鑴忔薄鍨冨溇銆佹竻娲佸墏銆佹秷姣掑墏绛夋棩鍖栧搧鍚庢湭鍙婃椂娓呮磥锛沑n娓呮磥鍓傘€佹秷姣掑墏绛夋棩鍖栧搧绋€閲婇厤姣斾笉褰擄紱\n宸ヤ綔鏃舵湭绌块槻婊戦瀷锛沑n婀挎粦鍦哄湴鏈缃绀虹墝锛沑n鐢ㄦ箍甯冩垨姘存竻娲佸甫鐢佃澶囥€?,
        "accident": "01 鐗╀綋鎵撳嚮\n07 瑙︾數\n29 鍏朵粬浜嬫晠",
        "cond": "always_if_canteen",
    },
    {
        "id": 4,
        "activity": "鏇存崲鐓ф槑",
        "hazard": "110502 杈ㄨ瘑閿欒\n120202 杩濈珷浣滀笟\n2101 璁惧銆佽鏂姐€佸伐鍏枫€侀檮浠剁己闄穃n2103 鐢靛嵄瀹砛n3110 閲囧厜鐓ф槑涓嶈壇",
        "unsafe_behavior": "浣滀笟浜哄憳鏈粡鍩硅鍚堟牸鎸佽瘉涓婂矖浣滀笟锛沑n鏈鏌ヤ綔涓氬伐鍏风粷缂樻湁鏁堟€э紱\n鏈┛鎴寸粷缂橀瀷銆佺粷缂樻墜濂椼€佸畨鍏ㄥ附绛夊姵鍔ㄩ槻鎶ょ敤鍝侊紱\n鏈厤澶囧悎鏍肩櫥楂樺櫒鍏凤紱\n涓嶆厧鐩存帴瑙︾甯︾數閮ㄤ綅锛沑n鏈纭灦璁句娇鐢ㄧ櫥楂樺櫒鍏凤紱\n浠庣櫥楂樺櫒鍏蜂笂涓嶆厧鎽旇惤銆?,
        "accident": "07 瑙︾數\n11 楂樺鍧犺惤\n29 鍏朵粬浜嬫晠",
        "cond": "always_if_canteen",
    },
    {
        "id": 5,
        "activity": "鏉愭枡鎼繍",
        "hazard": "110101 浣撳姏璐熻嵎瓒呴檺\n1102 鍋ュ悍鐘跺喌寮傚父\n210103 绋冲畾鎬у樊\n3101 瀹ゅ唴鍦伴潰婊慭n3104 瀹ゅ唴鍦伴潰涓嶅钩",
        "unsafe_behavior": "鎼繍瓒呴噸鏉愭枡锛沑n鎼繍鏃舵湭娉ㄦ剰鍛ㄨ竟鐜锛沑n鎼繍浜哄憳浣撳姏涓嶆敮寮鸿涓婂矖宸ヤ綔銆?,
        "accident": "01 鐗╀綋鎵撳嚮\n29 鍏朵粬浜嬫晠",
        "cond": "always_if_canteen",
    },
    {
        "id": 6,
        "activity": "鍨冨溇娓呰繍",
        "hazard": "1101 璐熻嵎瓒呴檺\n1102 鍋ュ悍鐘跺喌寮傚父\n210103 绋冲畾鎬у樊\n220107 鏄撶噧鍥轰綋\n210899 鍏朵粬杩愬姩鐗╁嵄瀹砛n3101 瀹ゅ唴鍦伴潰婊?,
        "unsafe_behavior": "娓呰繍鍨冨溇鏃舵惉杩愯秴閲嶏紱\n娓呯悊鏃舵湭娉ㄦ剰鍛ㄨ竟鐜锛沑n鏈敞鎰忛伩璁╁瀮鍦炬竻杩愯溅杈嗭紱\n鏈┛鎴撮槻婊戦瀷銆佸彛缃┿€佹墜濂楋紱\n浣滀笟鏃惰繚瑙勫惛鐑燂紝鏈唲鐏儫澶寸偣鐕冩槗鐕冨瀮鍦撅紱\n涓嶆厧鎵撶炕鍨冨溇妗躲€?,
        "accident": "01 鐗╀綋鎵撳嚮\n02 杞﹁締浼ゅ\n10 鐏伨\n29 鍏朵粬浜嬫晠",
        "cond": "always_if_canteen",
    },
    {
        "id": 7,
        "activity": "鐕冩皵浣跨敤",
        "hazard": "120202 杩濈珷浣滀笟\n210104 瀵嗗皝涓嶈壇\n210202 闃叉姢瑁呯疆銆佽鏂界己闄穃n2109 鏄庣伀\n220102 鏄撶噧姘斾綋\n3199 鍏朵粬瀹ゅ唴浣滀笟鐜涓嶈壇",
        "unsafe_behavior": "鐏跺彴鏈夋槑鐏棤浜虹収鐪嬶紱\n鏈畾鏈熷鐕冩皵绠￠亾銆侀榾闂ㄨ繘琛屾鏌ワ紱\n鏈埗瀹氱噧姘斿畨鍏ㄧ鐞嗗埗搴︼紱\n鏈寚瀹氫笓浜鸿礋璐ｇ噧姘斿垏鏂榾鍚棴锛沑n鏈鍙噧姘斾綋鎶ヨ鍣ㄥ畾鏈熸娴嬬淮鎶ゆ洿鏂帮紱\n涓嶆厧琚伓鐏儳浼わ紝琚伓鍏枫€佸帹鍏风儷浼ゃ€?,
        "accident": "09 鐏肩儷\n10 鐏伨\n18 鍙噧姘斾綋鐖嗙偢",
        "cond": "canteen_kitchen",
    },
    {
        "id": 8,
        "activity": "娌圭儫绠￠亾娓呮礂",
        "hazard": "120202 杩濈珷浣滀笟\n210201 鏃犻槻鎶n2109 鏄庣伀\n2299 鍏朵粬鍖栧鎬у嵄闄╁拰鏈夊鍥犵礌\n2301 鑷寸梾寰敓鐗‐n49 鍏朵粬绠＄悊鍥犵礌缂洪櫡",
        "unsafe_behavior": "鏈缃綔涓氬嵄闄╄鎴掔嚎銆佽绀烘爣璇嗭紱\n鏈仛闃叉姢杩涜娓呮礂浣滀笟锛沑n杩濊鎶界儫鎴栨槑鐏紱\n涓嶆厧鎽斿€掞紱\n浣滀笟鍚庢湭瀵圭幇鍦鸿繘琛屾竻娲佹竻鐞嗐€?,
        "accident": "10 鐏伨\n29 鍏朵粬浜嬫晠",
        "cond": "canteen_kitchen",
    },
    {
        "id": 9,
        "activity": "闅旀补鏈哄鐞?,
        "hazard": "120202 杩濈珷浣滀笟\n210203 闃叉姢涓嶅綋\n2103 鐢靛嵄瀹砛n2109 鏄庣伀\n2299 鍏朵粬鍖栧鎬у嵄闄╁拰鏈夊鍥犵礌\n2301 鑷寸梾寰敓鐗?,
        "unsafe_behavior": "浣滀笟鐜板満鏈湁鏁堥€氶锛沑n澶勭悊搴熸福銆佸簾娌规椂鏈┛鎴撮槻鎶ょ敤鍝侊紱\n鏈缃綔涓氬嵄闄╄鎴掔嚎銆佽绀烘爣璇嗭紱\n杩濊鎶界儫鎴栨槑鐏紱\n涓嶆厧鎽斿€掞紱\n鏈畾鏈熸鏌ユ紡鐢典繚鎶ゅ櫒绛夎缃殑瀹夊叏鏈夋晥鎬э紱\n鏈闅旀补鏈哄彲闈犳柇鐢碉紱\n鏈湪鐩稿簲鏂矾鍣ㄥ拰闅旂寮€鍏冲寤鸿鈥滅姝㈠悎闂革紝鏈変汉宸ヤ綔鈥濈殑鏍囪瘑鐗岋紱\n涓嶆厧浣垮簾娓ｃ€佸簾娌归泦瀛樻《鍊剧炕銆?,
        "accident": "07 瑙︾數\n10 鐏伨\n25 涓瘨\n26 绐掓伅\n29 鍏朵粬浜嬫晠",
        "cond": "canteen_grease_room",
    },
]


def _load_overview_basis():
    path = os.path.join(os.path.dirname(__file__), "data", "overview_basis.json")
    defaults = {
        "law": [],
        "policy": [],
        "standard": [],
        "term": [],
        "method": [],
        "step_intro": "",
        "step_items": [],
        "step_extra": [],
    }
    try:
        with open(path, "r", encoding="utf-8") as f:
            loaded = json.load(f) or {}
        if isinstance(loaded, dict):
            for key in defaults:
                val = loaded.get(key)
                if isinstance(defaults[key], list):
                    if isinstance(val, list):
                        defaults[key] = val
                elif isinstance(defaults[key], str):
                    if isinstance(val, str):
                        defaults[key] = val
    except Exception:
        pass
    return defaults


OVERVIEW_BASIS = _load_overview_basis()


"""

HAZARD_JHA_OFFICE_ROWS = [
    {
        "id": 1,
        "activity": "办公设备使用",
        "hazard": "210302 漏电\n210306 短路\n220107 易燃固体",
        "unsafe_behavior": "违规使用大功率电器；未定期检查漏电保护装置；下班未及时断电。",
        "accident": "07 触电\n10 火灾\n29 其他事故",
        "cond": "office_basic",
    },
    {
        "id": 2,
        "activity": "保洁作业",
        "hazard": "2103 电危害\n220202 皮肤刺激\n3101 地面湿滑",
        "unsafe_behavior": "清洁时未佩戴防护用品；湿滑地面未设置警示；带电设备周边违规用水。",
        "accident": "07 触电\n29 其他事故",
        "cond": "office_cleaning",
    },
]

HAZARD_JHA_CANTEEN_ROWS = [
    {
        "id": 1,
        "activity": "一般维修作业",
        "hazard": "2101 设备设施缺陷\n2103 电危害",
        "unsafe_behavior": "检维修前未检查工具和设备状态；作业时注意力不集中。",
        "accident": "07 触电\n29 其他事故",
        "cond": "always_if_canteen",
    },
    {
        "id": 2,
        "activity": "后厨设备使用",
        "hazard": "210302 漏电\n220107 易燃固体\n3101 地面湿滑",
        "unsafe_behavior": "设备使用后未及时断电；油污未及时清理；湿滑区域未做隔离。",
        "accident": "07 触电\n10 火灾\n29 其他事故",
        "cond": "always_if_canteen",
    },
]

def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not is_logged_in():
            return redirect(url_for("platform.login_view", next=request.path))
        bootstrap_platform_session()
        return view_func(*args, **kwargs)
    return wrapper

# ===== 2. 骞冲彴鐩磋揪鍏ュ彛 =====
@risk_report_bp.route("/risk-report/")
def index():
    if not is_logged_in():
        return redirect(url_for("platform.login_view", next=request.path))
    bootstrap_platform_session()
    return redirect(url_for("risk_report.product_entry", product_code=DEFAULT_PRODUCT_CODE))

# ===== 3. 鍏煎鏃х櫥褰曟帴鍙?=====
@risk_report_bp.route("/risk-report/login", methods=["GET", "POST"])
def login():
    if not is_logged_in():
        return redirect(url_for("platform.login_view", next="/risk-report/"))
    bootstrap_platform_session()
    if request.method == "POST":
        return jsonify({"success": True, "redirect": url_for("risk_report.product_entry", product_code=DEFAULT_PRODUCT_CODE)})
    return redirect(url_for("risk_report.product_entry", product_code=DEFAULT_PRODUCT_CODE))

# ===== 4. 棣栭〉 =====
@risk_report_bp.route("/risk-report/home")
@login_required
def home():
    return redirect(url_for("risk_report.product_entry", product_code=DEFAULT_PRODUCT_CODE))

# ===== 5. 浜у搧鍏ュ彛锛堟姤鍛婂垪琛級 =====
@risk_report_bp.route("/product/<product_code>")
@login_required
def product_entry(product_code):
    if product_code not in VALID_PRODUCTS:
        return "?????????", 403
    role, quota = get_user_quota(session["user_id"])
    reports = list_product_reports(session["user_id"], product_code)
    return render_template(
        "report_product.html",
        product_code=product_code,
        product_title=PRODUCT_TITLES.get(product_code, product_code),
        reports=reports,
        username=session["username"],
        role=role,
        quota=quota,
    )
# ===== 6. 鏂板缓椤圭洰鎺ュ彛 =====
@risk_report_bp.route("/project/create", methods=["POST"])
@login_required
def create_project():
    data = request.get_json(silent=True) or {}
    project_name = (data.get("project_name") or "").strip()
    company_name = (data.get("company_name") or "").strip()
    product_code = (data.get("product_code") or "").strip()

    if not all([project_name, company_name, product_code]):
        return jsonify({"success": False, "msg": "Request failed"})

    if product_code not in VALID_PRODUCTS:
        return jsonify({"success": False, "msg": "闈炴硶浜у搧绫诲瀷"})

    sql = """
        INSERT INTO project (project_name, company_name, product_code, owner_id)
        VALUES (%s, %s, %s, %s)
    """
    execute(sql, (project_name, company_name, product_code, session["user_id"]))
    return jsonify({"success": True})

# ===== 7. 椤圭洰鎶ュ憡鍒楄〃椤?=====
@risk_report_bp.route("/project/<int:project_id>/reports")
@login_required
def report_list(project_id):
    project = fetch_project_summary(project_id, session["user_id"])
    if not project:
        return "Report not found or no permission", 403
    reports = list_project_reports(project)
    role, quota = get_user_quota(session["user_id"])
    return render_template(
        "report_list.html",
        project=project,
        reports=reports,
        quota=quota,
        role=role,
    )
# ===== 8. 鍒犻櫎椤圭洰鎺ュ彛 =====
@risk_report_bp.route("/project/<int:project_id>/delete", methods=["POST"])
@login_required
def delete_project(project_id):
    """
    Delete project and related reports in one transaction.
    Deleting may be blocked by foreign key constraints (ON DELETE RESTRICT).
    """
    def _txn(conn, cursor):
        # 1) ?????????????????
        cursor.execute(
            *bind_owner_filter(
                "SELECT id FROM project WHERE id=%s AND owner_id=%s FOR UPDATE",
                (project_id, session["user_id"]),
                "owner_id",
            )
        )
        project = cursor.fetchone()
        if not project:
            return {"success": False, "msg": "Report not found or no permission"}

        # 2) ????????????
        cursor.execute(
            "SELECT COUNT(*) AS cnt FROM report WHERE project_id=%s",
            (project_id,)
        )
        cnt = cursor.fetchone()["cnt"]
        if cnt > 0:
            return {"success": False, "msg": "Report not found or no permission"}

        # 3) ????
        cursor.execute("DELETE FROM project WHERE id=%s", (project_id,))
        if cursor.rowcount == 0:
            return {"success": False, "msg": "Report not found or no permission"}

        return {"success": True}

    try:
        result = execute_in_txn(_txn)
        return jsonify(result)
    except pymysql.err.IntegrityError:
        # ?????????????
        return jsonify({"success": False, "msg": "Request failed"})
    except Exception:
        return jsonify({"success": False, "msg": "Request failed"})

# ===== 9. 鏂板缓鎶ュ憡鎺ュ彛 =====
@risk_report_bp.route("/report/create", methods=["POST"])
@login_required
def create_report():
    data = request.get_json(silent=True) or {}
    project_id = data.get("project_id")
    report_name = (data.get("report_name") or "").strip()

    if not project_id or not report_name:
        return jsonify({"success": False, "msg": "Request failed"})

    user_id = session["user_id"]

    def _txn(conn, cursor):
        # 1) ??????
        cursor.execute(
            *bind_owner_filter(
                "SELECT id FROM project WHERE id=%s AND owner_id=%s",
                (project_id, user_id),
                "owner_id",
            )
        )
        project = cursor.fetchone()
        if not project:
            return {"success": False, "msg": "Report not found or no permission"}


        # 2) ????
        cursor.execute(
            "INSERT INTO report (project_id, report_name, created_by) VALUES (%s, %s, %s)",
            (project_id, report_name, user_id)
        )
        return {"success": True, "report_id": cursor.lastrowid}

    try:
        result = execute_in_txn(_txn)
        return jsonify(result)
    except Exception:
        return jsonify({"success": False, "msg": "Request failed"})


# ===== 9.1 鐩存帴鏂板缓鎶ュ憡鎺ュ彛 =====
@risk_report_bp.route("/report/create_direct", methods=["POST"])
@login_required
def create_report_direct():
    data = request.get_json(silent=True) or {}
    report_name = (data.get("report_name") or "").strip()
    company_name = (data.get("company_name") or "").strip()
    product_code = (data.get("product_code") or "").strip()

    if not all([report_name, company_name, product_code]):
        return jsonify({"success": False, "msg": "Request failed"})

    if product_code not in VALID_PRODUCTS:
        return jsonify({"success": False, "msg": "闈炴硶浜у搧绫诲瀷"})

    user_id = session["user_id"]

    def _txn(conn, cursor):
        cursor.execute(
            """
            INSERT INTO project (project_name, company_name, product_code, owner_id)
            VALUES (%s, %s, %s, %s)
            """,
            (report_name, company_name, product_code, user_id)
        )
        project_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO report (project_id, report_name, created_by) VALUES (%s, %s, %s)",
            (project_id, report_name, user_id)
        )
        return {"success": True, "report_id": cursor.lastrowid}

    try:
        result = execute_in_txn(_txn)
        return jsonify(result)
    except Exception:
        return jsonify({"success": False, "msg": "Request failed"})

# ===== 10. 鍒犻櫎鎶ュ憡鎺ュ彛 =====
@risk_report_bp.route("/report/<int:report_id>/delete", methods=["POST"])
@login_required
def delete_report(report_id):
    user_id = session["user_id"]

    def _txn(conn, cursor):
        cursor.execute(
            *bind_owner_filter(
                """
                SELECT r.id, r.status
                FROM report r
                JOIN project p ON r.project_id = p.id
                WHERE r.id=%s AND p.owner_id=%s
                FOR UPDATE
                """,
                (report_id, user_id),
            )
        )
        report = cursor.fetchone()
        if not report:
            return {"success": False, "msg": "Report not found or no permission"}

        if report["status"] != "draft":
            return {"success": False, "msg": "Report not found or no permission"}

        cursor.execute("DELETE FROM report WHERE id=%s", (report_id,))
        if cursor.rowcount == 0:
            return {"success": False, "msg": "Report not found or no permission"}

        return {"success": True}

    try:
        result = execute_in_txn(_txn)
        return jsonify(result)
    except Exception:
        return jsonify({"success": False, "msg": "Request failed"})

# ===== 11. 鐢熸垚鎶ュ憡鎺ュ彛 =====
@risk_report_bp.route("/report/<int:report_id>/generate", methods=["POST"])
def generate_report(report_id):
    if "user_id" not in session:
        return jsonify({"success": False, "msg": "Request failed"})

    user_id = session["user_id"]

    def _txn(conn, cursor):
        # 1) ????????????????
        cursor.execute(
            *bind_owner_filter(
                """
                SELECT r.id, r.status
                FROM report r
                JOIN project p ON r.project_id = p.id
                WHERE r.id=%s AND p.owner_id=%s
                FOR UPDATE
                """,
                (report_id, user_id),
            )
        )
        report = cursor.fetchone()
        if not report:
            return {"success": False, "msg": "Report not found or no permission"}

        if report["status"] != "draft":
            return {"success": False, "msg": "Report not found or no permission"}

        # 2) ??????????/???
        cursor.execute(
            "SELECT role, max_reports FROM users WHERE id=%s FOR UPDATE",
            (user_id,)
        )
        u = cursor.fetchone()
        if not u:
            return {"success": False, "msg": "Report not found or no permission"}

        role = u["role"]
        quota = u["max_reports"] if u["max_reports"] is not None else 0

        # ????????
        if role != "admin" and quota <= 0:
            return {"success": False, "msg": "Report not found or no permission"}

        # 3) ??????????????
        cursor.execute(
            """
            UPDATE report
            SET status='generated',
                generated_at=NOW()
            WHERE id=%s AND status='draft'
            """,
            (report_id,)
        )
        if cursor.rowcount == 0:
            return {"success": False, "msg": "Report not found or no permission"}

        # 4) ???????????
        if role != "admin":
            cursor.execute(
                """
                UPDATE users
                SET max_reports = max_reports - 1
                WHERE id=%s AND max_reports > 0
                """,
                (user_id,)
            )
            if cursor.rowcount == 0:
                return {"success": False, "msg": "Report not found or no permission"}

        return {"success": True}

    try:
        result = execute_in_txn(_txn)
        return jsonify(result)
    except Exception:
        return jsonify({"success": False, "msg": "Request failed"})



# ===== 12. 鎶ュ憡缂栬緫椤?=====
register_report_page_routes(
    risk_report_bp,
    login_required=login_required,
    build_page_flow=build_page_flow,
    page_flow=PAGE_FLOW,
    hazard_payloads={
        "major": HAZARD_MAJOR_ROWS,
        "base": HAZARD_BASE_ROWS,
        "office": HAZARD_OFFICE_ROWS,
        "canteen": HAZARD_CANTEEN_ROWS,
        "utility": HAZARD_UTILITY_ROWS,
        "jha_office": HAZARD_JHA_OFFICE_ROWS,
        "jha_canteen": HAZARD_JHA_CANTEEN_ROWS,
    },
)

@risk_report_bp.route("/report/<int:report_id>/team/data", methods=["GET", "POST"])
@login_required
def report_team_data(report_id):
    user_id = session["user_id"]

    sql_report = """
        SELECT r.id, r.status
        FROM report r
        JOIN project p ON r.project_id = p.id
        WHERE r.id=%s AND p.owner_id=%s
        LIMIT 1
    """
    report = query_owned_one(sql_report, (report_id, user_id))
    if not report:
        return jsonify({"success": False, "msg": "Report not found or no permission"}), 403

    if request.method == "GET":
        rows = query_all(
            """
            SELECT role, name, department, duty, sort_order
            FROM report_personnel
            WHERE report_id=%s
            ORDER BY
                CASE role WHEN 'leader' THEN 1 WHEN 'deputy' THEN 2 ELSE 3 END,
                sort_order ASC, id ASC
            """,
            (report_id,)
        )

        leader = {"name": "", "department": "", "duty": ""}
        deputy = {"name": "", "department": "", "duty": ""}
        members = []
        for r in rows:
            item = {
                "name": r.get("name") or "",
                "department": r.get("department") or "",
                "duty": r.get("duty") or "",
            }
            if r["role"] == "leader":
                leader = item
            elif r["role"] == "deputy":
                deputy = item
            else:
                members.append(item)

        if not members:
            members = [{"name": "", "department": "", "duty": ""}]

        return jsonify({
            "success": True,
            "status": report["status"],
            "leader": leader,
            "deputy": deputy,
            "members": members,
        })

    # ??????
    if report["status"] != "draft":
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    payload = request.get_json(silent=True) or {}
    leader = payload.get("leader") or {}
    deputy = payload.get("deputy") or {}
    members = payload.get("members") or []

    if not isinstance(members, list):
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    def norm_person(p):
        return (
            (p.get("name") or "").strip(),
            (p.get("department") or "").strip(),
            (p.get("duty") or "").strip(),
        )

    leader_name, leader_dept, leader_duty = norm_person(leader)
    deputy_name, deputy_dept, deputy_duty = norm_person(deputy)

    conn = get_conn()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                *bind_owner_filter(
                    """
                    SELECT r.id, r.status
                    FROM report r
                    JOIN project p ON r.project_id = p.id
                    WHERE r.id=%s AND p.owner_id=%s
                    FOR UPDATE
                    """,
                    (report_id, user_id),
                )
            )
            rpt = cursor.fetchone()
            if not rpt:
                conn.rollback()
                return jsonify({"success": False, "msg": "Report not found or no permission"}), 403
            if rpt["status"] != "draft":
                conn.rollback()
                return jsonify({"success": False, "msg": "Invalid request"}), 400

            cursor.execute("DELETE FROM report_personnel WHERE report_id=%s", (report_id,))

            insert_sql = """
                INSERT INTO report_personnel (report_id, role, name, department, duty, sort_order)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(
                insert_sql,
                (report_id, "leader", leader_name, leader_dept, leader_duty, 0)
            )
            cursor.execute(
                insert_sql,
                (report_id, "deputy", deputy_name, deputy_dept, deputy_duty, 0)
            )

            sort_order = 1
            for m in members:
                name, dept, duty = norm_person(m)
                cursor.execute(
                    insert_sql,
                    (report_id, "member", name, dept, duty, sort_order)
                )
                sort_order += 1

        conn.commit()
        return jsonify({"success": True, "saved": len(members) + 2})
    except Exception:
        conn.rollback()
        return jsonify({"success": False, "msg": "Server error"}), 500
    finally:
        conn.close()


# ===== 12.1 瀵煎嚭鎶ュ憡锛圝SON锛?=====
@risk_report_bp.route("/report/<int:report_id>/download", methods=["GET"])
@login_required
def download_report(report_id):
    report = fetch_report_summary(report_id, session["user_id"])
    if not report:
        return jsonify({"success": False, "msg": "Report not found or no permission"}), 403
    if report["status"] == "draft":
        return jsonify({"success": False, "msg": "Invalid request"}), 400
    content = fetch_report_content(report_id, REPORT_FIELD_KEYS)
    return build_json_download_response(report, content, report_id)
@risk_report_bp.route("/report/<int:report_id>/export/docx", methods=["GET"])
@login_required
def export_report_docx(report_id):
    report = fetch_report_summary(report_id, session["user_id"])
    if not report:
        return jsonify({"success": False, "msg": "Report not found or no permission"}), 403

    if report["status"] == "draft":
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    content = fetch_report_content(report_id, REPORT_FIELD_KEYS)
    team_rows = fetch_report_personnel(report_id)

    doc = Document()
    doc.add_heading(report.get("report_name") or f"Report {report_id}", level=1)
    doc.add_paragraph(f"Project: {report.get('project_name') or ''}")
    doc.add_paragraph(f"Product: {report.get('product_code') or ''}")
    doc.add_paragraph(f"Status: {report.get('status') or ''}")

    if team_rows:
        doc.add_heading("Team", level=2)
        team_table = doc.add_table(rows=1, cols=4)
        team_table.rows[0].cells[0].text = "Role"
        team_table.rows[0].cells[1].text = "Name"
        team_table.rows[0].cells[2].text = "Department"
        team_table.rows[0].cells[3].text = "Duty"
        for row in team_rows:
            data_row = team_table.add_row()
            data_row.cells[0].text = row.get("role") or ""
            data_row.cells[1].text = row.get("name") or ""
            data_row.cells[2].text = row.get("department") or ""
            data_row.cells[3].text = row.get("duty") or ""

    doc.add_heading("Content", level=2)
    content_table = doc.add_table(rows=1, cols=2)
    content_table.rows[0].cells[0].text = "Field"
    content_table.rows[0].cells[1].text = "Value"
    for key in sorted(content.keys()):
        row = content_table.add_row()
        row.cells[0].text = str(key)
        row.cells[1].text = str(content.get(key) or "")

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    report_name = report.get("report_name") or "report"
    return build_docx_download_response(buf, report_name, report_id)

    return build_docx_download_response(buf, report_name, report_id)
@risk_report_bp.route("/report/<int:report_id>/layout/upload", methods=["POST"])
@login_required
def upload_layout_image(report_id):
    user_id = session["user_id"]
    slot = (request.form.get("slot") or "").strip()
    file = request.files.get("file")

    if slot not in {"1", "2"}:
        return jsonify({"success": False, "msg": "Invalid request"}), 400
    if not file or not file.filename:
        return jsonify({"success": False, "msg": "璇烽€夋嫨鏂囦欢"}), 400

    sql = """
        SELECT r.id, r.status
        FROM report r
        JOIN project p ON r.project_id = p.id
        WHERE r.id=%s AND p.owner_id=%s
        LIMIT 1
    """
    report = query_owned_one(sql, (report_id, user_id))
    if not report:
        return jsonify({"success": False, "msg": "Report not found or no permission"}), 403
    if report["status"] != "draft":
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    filename = secure_filename(file.filename)
    ext = os.path.splitext(filename)[1].lower()
    if ext not in {".png", ".jpg", ".jpeg"}:
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    try:
        report_dir = ensure_report_upload_dir(report_id)
        dest_name = f"layout_{slot}{ext}"
        dest_path = report_dir / dest_name
        file.save(str(dest_path))

        rel_path = f"report_{report_id}/{dest_name}"
        key = f"layout_image_{slot}"
        execute(
            """
            INSERT INTO report_content (report_id, field_key, field_value)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE field_value=VALUES(field_value), updated_at=CURRENT_TIMESTAMP
            """,
            (report_id, key, rel_path)
        )
        return jsonify({"success": True, "path": rel_path, "url": f"/uploads/{rel_path}"})
    except Exception as e:
        return jsonify({"success": False, "msg": f"Upload failed: {e}"}), 500

@risk_report_bp.route("/report/<int:report_id>/layout/delete", methods=["POST"])
@login_required
def delete_layout_image(report_id):
    user_id = session["user_id"]
    data = request.get_json(silent=True) or {}
    slot = str(data.get("slot") or "").strip()

    if slot not in {"1", "2"}:
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    sql = """
        SELECT r.id, r.status
        FROM report r
        JOIN project p ON r.project_id = p.id
        WHERE r.id=%s AND p.owner_id=%s
        LIMIT 1
    """
    report = query_owned_one(sql, (report_id, user_id))
    if not report:
        return jsonify({"success": False, "msg": "Report not found or no permission"}), 403
    if report["status"] != "draft":
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    key = f"layout_image_{slot}"
    row = query_one(
        """
        SELECT field_value
        FROM report_content
        WHERE report_id=%s AND field_key=%s
        LIMIT 1
        """,
        (report_id, key)
    )
    rel_path = row["field_value"] if row else ""

    execute(
        "DELETE FROM report_content WHERE report_id=%s AND field_key=%s",
        (report_id, key)
    )

    if rel_path:
        full = resolve_upload_path(rel_path)
        if full.is_file():
            try:
                full.unlink()
            except Exception:
                pass

    return jsonify({"success": True})






@risk_report_bp.route("/report/<int:report_id>/company/org/delete", methods=["POST"])
@login_required
def delete_company_org_image(report_id):
    user_id = session["user_id"]

    sql = """
        SELECT r.id, r.status
        FROM report r
        JOIN project p ON r.project_id = p.id
        WHERE r.id=%s AND p.owner_id=%s
        LIMIT 1
    """
    report = query_owned_one(sql, (report_id, user_id))
    if not report:
        return jsonify({"success": False, "msg": "Report not found or no permission"}), 403
    if report["status"] != "draft":
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    key = "company_safety_org_image"
    row = query_one(
        """
        SELECT field_value
        FROM report_content
        WHERE report_id=%s AND field_key=%s
        LIMIT 1
        """,
        (report_id, key)
    )
    rel_path = row["field_value"] if row else ""

    execute(
        "DELETE FROM report_content WHERE report_id=%s AND field_key=%s",
        (report_id, key)
    )

    if rel_path:
        full = resolve_upload_path(rel_path)
        if full.is_file():
            try:
                full.unlink()
            except Exception:
                pass

    return jsonify({"success": True})
@risk_report_bp.route("/report/<int:report_id>/property/org/upload", methods=["POST"])
@login_required
def upload_property_org_image(report_id):
    user_id = session["user_id"]
    file = request.files.get("file")

    if not file or not file.filename:
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    sql = """
        SELECT r.id, r.status
        FROM report r
        JOIN project p ON r.project_id = p.id
        WHERE r.id=%s AND p.owner_id=%s
        LIMIT 1
    """
    report = query_owned_one(sql, (report_id, user_id))
    if not report:
        return jsonify({"success": False, "msg": "Report not found or no permission"}), 403
    if report["status"] != "draft":
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    filename = secure_filename(file.filename)
    ext = os.path.splitext(filename)[1].lower()
    if ext not in {".png", ".jpg", ".jpeg"}:
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    try:
        report_dir = ensure_report_upload_dir(report_id)
        dest_name = f"property_org{ext}"
        dest_path = report_dir / dest_name
        file.save(str(dest_path))

        rel_path = f"report_{report_id}/{dest_name}"
        execute(
            """
            INSERT INTO report_content (report_id, field_key, field_value)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE field_value=VALUES(field_value), updated_at=CURRENT_TIMESTAMP
            """,
            (report_id, "property_safety_org_image", rel_path)
        )
        return jsonify({"success": True, "path": rel_path, "url": f"/uploads/{rel_path}"})
    except Exception as e:
        return jsonify({"success": False, "msg": f"Server error: {e}"}), 500


@risk_report_bp.route("/report/<int:report_id>/property/org/delete", methods=["POST"])
@login_required
def delete_property_org_image(report_id):
    user_id = session["user_id"]

    sql = """
        SELECT r.id, r.status
        FROM report r
        JOIN project p ON r.project_id = p.id
        WHERE r.id=%s AND p.owner_id=%s
        LIMIT 1
    """
    report = query_owned_one(sql, (report_id, user_id))
    if not report:
        return jsonify({"success": False, "msg": "\u6743\u9650\u4e0d\u8db3"}), 403
    if report["status"] != "draft":
        return jsonify({"success": False, "msg": "\u5df2\u7ecf\u9501\u5b9a\uff0c\u65e0\u6cd5\u4fee\u6539"}), 400

    key = "property_safety_org_image"
    row = query_one(
        """
        SELECT field_value
        FROM report_content
        WHERE report_id=%s AND field_key=%s
        LIMIT 1
        """,
        (report_id, key)
    )
    rel_path = row["field_value"] if row else ""

    execute(
        "DELETE FROM report_content WHERE report_id=%s AND field_key=%s",
        (report_id, key)
    )

    if rel_path:
        full = resolve_upload_path(rel_path)
        if full.is_file():
            try:
                full.unlink()
            except Exception:
                pass

    return jsonify({"success": True})

@risk_report_bp.route("/report/<int:report_id>/company/org/upload", methods=["POST"])
@login_required
def upload_company_org_image(report_id):
    user_id = session["user_id"]
    file = request.files.get("file")

    if not file or not file.filename:
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    sql = """
        SELECT r.id, r.status
        FROM report r
        JOIN project p ON r.project_id = p.id
        WHERE r.id=%s AND p.owner_id=%s
        LIMIT 1
    """
    report = query_owned_one(sql, (report_id, user_id))
    if not report:
        return jsonify({"success": False, "msg": "Report not found or no permission"}), 403
    if report["status"] != "draft":
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    filename = secure_filename(file.filename)
    ext = os.path.splitext(filename)[1].lower()
    if ext not in {".png", ".jpg", ".jpeg"}:
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    try:
        report_dir = ensure_report_upload_dir(report_id)
        dest_name = f"company_org{ext}"
        dest_path = report_dir / dest_name
        file.save(str(dest_path))

        rel_path = f"report_{report_id}/{dest_name}"
        execute(
            """
            INSERT INTO report_content (report_id, field_key, field_value)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE field_value=VALUES(field_value), updated_at=CURRENT_TIMESTAMP
            """,
            (report_id, "company_safety_org_image", rel_path)
        )
        return jsonify({"success": True, "path": rel_path, "url": f"/uploads/{rel_path}"})
    except Exception as e:
        return jsonify({"success": False, "msg": f"Server error: {e}"}), 500



# ===== 涓婁紶鏂囦欢璁块棶璺敱 =====
@risk_report_bp.route("/uploads/<path:filename>")
def serve_uploads(filename):
    safe_path = os.path.normpath(filename).replace("..", "")
    full_path = resolve_upload_path(safe_path)
    if not full_path.is_file():
        return "Page not found", 404
    return send_file(str(full_path))


# ===== 13. 鑾峰彇鎶ュ憡鍐呭锛圝SON锛?=====
@risk_report_bp.route("/report/<int:report_id>/content", methods=["GET"])
@login_required
def get_report_content(report_id):
    user_id = session["user_id"]

    # ????
    sql_report = """
        SELECT r.id, r.status
        FROM report r
        JOIN project p ON r.project_id = p.id
        WHERE r.id=%s AND p.owner_id=%s
        LIMIT 1
    """
    report = query_owned_one(sql_report, (report_id, user_id))
    if not report:
        return jsonify({"success": False, "msg": "Report not found or no permission"}), 403

    sql = """
        SELECT field_key, field_value, updated_at
        FROM report_content
        WHERE report_id=%s
    """
    rows = query_all(sql, (report_id,))
    data = {
        r["field_key"]: (r["field_value"] if r["field_value"] is not None else "")
        for r in rows
        if r["field_key"] in REPORT_FIELD_KEYS
    }

    return jsonify({
        "success": True,
        "status": report["status"],
        "data": data
    })


# ===== 14. 淇濆瓨鎶ュ憡鍐呭锛圝SON锛?=====
@risk_report_bp.route("/report/<int:report_id>/content", methods=["POST"])
@login_required
def save_report_content(report_id):
    user_id = session["user_id"]
    payload = request.get_json(silent=True) or {}
    content = payload.get("content")

    if not isinstance(content, dict):
        return jsonify({"success": False, "msg": "Invalid request"}), 400

    conn = get_conn()
    try:
        with conn.cursor() as cursor:
            # 1) ????????????????????
            cursor.execute(
                *bind_owner_filter(
                    """
                    SELECT r.id, r.status
                    FROM report r
                    JOIN project p ON r.project_id = p.id
                    WHERE r.id=%s AND p.owner_id=%s
                    FOR UPDATE
                    """,
                    (report_id, user_id),
                )
            )
            report = cursor.fetchone()
            if not report:
                conn.rollback()
                return jsonify({"success": False, "msg": "Report not found or no permission"}), 403

            if report["status"] != "draft":
                conn.rollback()
                return jsonify({"success": False, "msg": "Invalid request"}), 400

            # 2) ???????????
            upsert_sql = """
                INSERT INTO report_content (report_id, field_key, field_value)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    field_value = VALUES(field_value),
                    updated_at = CURRENT_TIMESTAMP
            """

            batch = []
            for k, v in content.items():
                if k is None:
                    continue
                key = str(k).strip()
                if not key or key not in REPORT_FIELD_KEYS:
                    continue
                val = "" if v is None else str(v)
                batch.append((report_id, key, val))

            # ?????????????????
            cursor.execute(
                """
                DELETE FROM report_content
                WHERE report_id=%s AND field_key NOT IN %s
                """,
                (report_id, tuple(REPORT_FIELD_KEYS))
            )

            if batch:
                cursor.executemany(upsert_sql, batch)

        conn.commit()
        return jsonify({"success": True, "saved": len(batch)})
    except Exception:
        conn.rollback()
        return jsonify({"success": False, "msg": "Server error"}), 500
    finally:
        conn.close()

# ===== 閫€鍑虹櫥褰?=====
@risk_report_bp.route("/risk-report/logout")
def logout():
    clear_current_user_session()
    return redirect("/dashboard")

if __name__ == "__main__":
    debug_app = Flask(__name__)
    debug_app.secret_key = os.getenv("RISK_REPORT_SECRET_KEY", "risk_system_secret_key")
    debug_app.register_blueprint(risk_report_bp)
    debug_app.run(debug=True)



