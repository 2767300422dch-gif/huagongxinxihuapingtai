import io
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple

from openpyxl import load_workbook

from .state_store import (
    DATA_DIR,
    DEFAULT_COMPANY_COUNT,
    INITIAL_ISSUE_ROWS,
    MAX_ISSUES_PER_COMPANY,
    blank_issue,
    default_company_names,
)

try:
    import xlrd
except ImportError:
    xlrd = None


BASE_DIR = Path(__file__).resolve().parent.parent
IMPORT_TEMPLATE_FILE = DATA_DIR / "import_template.xlsx"
EXCEL_SUFFIXES = {".xlsx", ".xlsm", ".xltx", ".xltm", ".xls"}
OLE2_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"


def _to_text(value) -> str:
    return str(value).strip() if value is not None else ""


def _to_float(value) -> float:
    if value is None:
        return 0.0
    try:
        return float(value)
    except Exception:
        text = _to_text(value).replace(",", "")
        try:
            return float(text)
        except Exception:
            return 0.0


def _is_excel_file(path: Path) -> bool:
    return path.is_file() and not path.name.startswith("~$") and path.suffix.lower() in EXCEL_SUFFIXES


def _resolve_env_workbook(env_path: str) -> Path | None:
    raw = _to_text(env_path)
    if not raw:
        return None
    path = Path(raw).expanduser()
    candidates = [path]
    if not path.is_absolute():
        candidates.append((BASE_DIR / path).resolve())
    for candidate in candidates:
        if candidate.exists() and candidate.is_file():
            return candidate.resolve()
    return None


def _list_excel_candidates() -> List[Path]:
    candidates: List[Path] = []
    for root in [DATA_DIR, BASE_DIR, Path.home() / "Desktop"]:
        if not root.exists():
            continue
        try:
            for path in root.rglob("*"):
                if _is_excel_file(path):
                    candidates.append(path)
        except Exception:
            continue
    dedup = {str(path.resolve()): path.resolve() for path in candidates}
    return sorted(dedup.values(), key=lambda path: str(path).lower())


class _CellAdapter:
    def __init__(self, value):
        self.value = value


class _XlrdSheetAdapter:
    def __init__(self, sheet):
        self._sheet = sheet
        self.title = _to_text(sheet.name)
        self.max_row = sheet.nrows
        self.max_column = sheet.ncols

    def cell(self, row_idx: int, col_idx: int):
        row_zero = row_idx - 1
        col_zero = col_idx - 1
        if row_zero < 0 or col_zero < 0:
            return _CellAdapter("")
        if row_zero >= self.max_row or col_zero >= self.max_column:
            return _CellAdapter("")
        return _CellAdapter(self._sheet.cell_value(row_zero, col_zero))


class _WorkbookAdapter:
    def __init__(self, sheets):
        self.worksheets = sheets


def _load_workbook_from_bytes(raw: bytes, filename: str, *, data_only: bool = True, read_only: bool = False):
    suffix = Path(_to_text(filename)).suffix.lower()
    prefer_xlrd = suffix == ".xls" or raw.startswith(OLE2_MAGIC)

    if prefer_xlrd:
        if xlrd is None:
            raise ValueError("当前环境缺少 xlrd，无法导入 .xls 文件")
        book = xlrd.open_workbook(file_contents=raw)
        return _WorkbookAdapter([_XlrdSheetAdapter(sheet) for sheet in book.sheets()])

    return load_workbook(io.BytesIO(raw), data_only=data_only, read_only=read_only)


def _load_local_workbook(path: Path, *, data_only: bool = True, read_only: bool = False):
    return _load_workbook_from_bytes(path.read_bytes(), path.name, data_only=data_only, read_only=read_only)


def _load_import_workbook(raw: bytes, filename: str):
    return _load_workbook_from_bytes(raw, filename, data_only=True, read_only=False)


def _is_score_workbook(path: Path, factor_fields: list[tuple[str, str]]) -> bool:
    try:
        workbook = _load_local_workbook(path, data_only=True, read_only=True)
    except Exception:
        return False
    worksheet = workbook.worksheets[0]
    if worksheet.max_column < 8:
        return False
    seen = set()
    for row_idx in range(1, min(worksheet.max_row, 120) + 1):
        factor = _to_text(worksheet.cell(row_idx, 2).value)
        if factor:
            seen.add(factor[:1])
    return len(seen.intersection({label for label, _ in factor_fields})) >= len(factor_fields)


def find_score_workbook(factor_fields: list[tuple[str, str]]) -> Path:
    env_path = _to_text(os.getenv("SCORE_WORKBOOK_PATH", ""))
    if env_path:
        resolved = _resolve_env_workbook(env_path)
        if resolved:
            return resolved
        raise FileNotFoundError(f"SCORE_WORKBOOK_PATH not found: {env_path}")

    for path in _list_excel_candidates():
        if path.resolve() == IMPORT_TEMPLATE_FILE.resolve():
            continue
        if "危险度取值" in path.name or "score" in path.name.lower() or _is_score_workbook(path, factor_fields):
            return path
    raise FileNotFoundError("score workbook not found")


def find_company_source_workbook() -> Path | None:
    env_path = _to_text(os.getenv("COMPANY_WORKBOOK_PATH", ""))
    if env_path:
        return _resolve_env_workbook(env_path)

    for path in _list_excel_candidates():
        if path.name.startswith("1 ") or "隐患清单" in path.name:
            return path
    return None


def find_import_template_workbook() -> Path | None:
    env_path = _to_text(os.getenv("IMPORT_TEMPLATE_PATH", ""))
    if env_path:
        return _resolve_env_workbook(env_path)

    if IMPORT_TEMPLATE_FILE.exists():
        return IMPORT_TEMPLATE_FILE.resolve()

    for path in _list_excel_candidates():
        if "模板" in path.name and "样式" in path.name:
            return path
    return None


def parse_score_workbook(score_workbook: Path, factor_fields: list[tuple[str, str]]) -> Tuple[Dict[str, List[dict]], Dict[str, dict]]:
    workbook = _load_local_workbook(score_workbook, data_only=True)
    worksheet = workbook.worksheets[0]
    factor_label_to_code = {label: code for label, code in factor_fields}
    options_by_code: Dict[str, List[dict]] = {code: [] for _, code in factor_fields}
    option_lookup: Dict[str, dict] = {}
    current_factor = ""
    current_category = ""

    for row_idx in range(4, worksheet.max_row + 1):
        factor = _to_text(worksheet.cell(row_idx, 2).value)
        category = _to_text(worksheet.cell(row_idx, 4).value)
        content = _to_text(worksheet.cell(row_idx, 5).value)
        high_val = worksheet.cell(row_idx, 6).value
        mid_val = worksheet.cell(row_idx, 7).value
        low_val = worksheet.cell(row_idx, 8).value

        if factor:
            current_factor = factor[:1]
        if category:
            current_category = category
        if not current_factor or not current_category or not content:
            continue

        if high_val is not None:
            score = _to_float(high_val)
            level = "高度危险"
        elif mid_val is not None:
            score = _to_float(mid_val)
            level = "中度危险"
        elif low_val is not None:
            score = _to_float(low_val)
            level = "低危险"
        else:
            score = 0.0
            level = "未分级"

        code = factor_label_to_code.get(current_factor)
        if not code:
            continue

        option_id = f"{code}|{current_category}|{content}"
        item = {
            "id": option_id,
            "factor_label": current_factor,
            "factor_code": code,
            "category": current_category,
            "content": content,
            "score": score,
            "level": level,
            "display": f"{current_category} -> {content} ({level} {score:g})",
        }
        options_by_code[code].append(item)
        option_lookup[option_id] = item

    total_options = sum(len(options) for options in options_by_code.values())
    if total_options == 0:
        raise ValueError(f"score workbook parsed 0 options: {score_workbook}")
    return options_by_code, option_lookup


def _find_import_header_row(worksheet) -> int:
    header_row, _ = _find_import_header_layout(worksheet)
    return header_row


def _find_import_header_layout(worksheet) -> Tuple[int, Dict[str, int]]:
    labels = {
        "desc": "隐患描述",
        "ren": "人的因素",
        "ji": "机的因素",
        "huan": "环的因素",
        "guan": "管的因素",
    }
    scan_cols = min(worksheet.max_column, 20)

    for row_idx in range(1, min(worksheet.max_row, 40) + 1):
        layout: Dict[str, int] = {}
        for col_idx in range(1, scan_cols + 1):
            cell_text = _to_text(worksheet.cell(row_idx, col_idx).value)
            for key, label in labels.items():
                if key not in layout and label in cell_text:
                    layout[key] = col_idx
        if len(layout) == len(labels):
            return row_idx, layout
    return 0, {}


def _extract_company_name_text(value) -> str:
    text = re.sub(r"\s+", " ", _to_text(value))
    if not text:
        return ""
    match = re.search(r"企业名称\s*[:：]?\s*(.+)", text)
    if match:
        return match.group(1).strip()
    return text


def _sheet_company_name(worksheet, header_row: int) -> str:
    header_token = _to_text(worksheet.cell(header_row, 1).value)
    title = _to_text(worksheet.title)
    top = ""
    for col_idx in range(1, min(worksheet.max_column, 6) + 1):
        candidate = _extract_company_name_text(worksheet.cell(1, col_idx).value)
        if candidate and candidate != header_token and candidate not in {"序号", "企业名称"}:
            top = candidate
            break

    zone_name = ""
    if title:
        if re.fullmatch(r"[A-Za-z]", title):
            zone_name = f"{title.upper()}园区"
        elif "园区" in title:
            zone_name = title

    has_top_name = top and top != header_token and top not in {"序号"}
    if has_top_name and not re.fullmatch(r"[A-Za-z]", top):
        return f"{zone_name}-{top}" if zone_name else top

    if zone_name:
        return zone_name
    return title or "企业"


def load_default_company_names(company_workbook: Path | None) -> List[str]:
    if company_workbook is None:
        return default_company_names()

    try:
        workbook = _load_local_workbook(company_workbook, data_only=True)
        names: List[str] = []
        seen = set()
        for worksheet in workbook.worksheets:
            header_row = _find_import_header_row(worksheet)
            if not header_row:
                continue
            name = _sheet_company_name(worksheet, header_row)
            if name and name not in seen:
                seen.add(name)
                names.append(name)

        if not names and workbook.worksheets:
            worksheet = workbook.worksheets[0]
            for row_idx in range(1, min(worksheet.max_row, 50) + 1):
                value = worksheet.cell(row_idx, 2).value
                name = _extract_company_name_text(value)
                if name and name not in {"企业名称"} and name not in seen:
                    seen.add(name)
                    names.append(name)

    except Exception:
        names = []

    while len(names) < DEFAULT_COMPANY_COUNT:
        names.append(f"企业{len(names) + 1}")
    return names


def _norm_for_match(text: str) -> str:
    value = _to_text(text).lower()
    if not value:
        return ""
    value = value.replace("（", "(").replace("）", ")")
    value = value.replace("->", "").replace("=>", "").replace("＞", "")
    value = re.sub(r"[\s\t\r\n]+", "", value)
    value = re.sub(r"[,，:：;；、。()（）\[\]{}'\"|]", "", value)
    value = value.replace("/", "")
    return value


def build_import_match_cache(options_by_code: Dict[str, List[dict]]) -> Dict[str, dict]:
    cache: Dict[str, dict] = {}
    for code, options in options_by_code.items():
        entries = []
        category_defaults: Dict[str, dict] = {}
        for option in options:
            category_norm = _norm_for_match(option.get("category"))
            content_norm = _norm_for_match(option.get("content"))
            score = _to_float(option.get("score"))
            entry = {
                "id": option.get("id", ""),
                "category": _to_text(option.get("category")),
                "content": _to_text(option.get("content")),
                "category_norm": category_norm,
                "content_norm": content_norm,
                "score": score,
            }
            entries.append(entry)
            if category_norm:
                previous = category_defaults.get(category_norm)
                if previous is None or score > previous["score"]:
                    category_defaults[category_norm] = entry
        cache[code] = {"entries": entries, "category_defaults": category_defaults}
    return cache


def _pick_category_default(code: str, category_name: str, cache: Dict[str, dict]) -> str:
    category_norm = _norm_for_match(category_name)
    if not category_norm:
        return ""
    default = cache.get(code, {}).get("category_defaults", {}).get(category_norm)
    return default["id"] if default else ""


def _pick_content_default(code: str, content_name: str, cache: Dict[str, dict]) -> str:
    content_norm = _norm_for_match(content_name)
    if not content_norm:
        return ""
    for entry in cache.get(code, {}).get("entries", []):
        if entry.get("content_norm") == content_norm:
            return entry.get("id", "")
    return ""


def _match_exact_or_category(text: str, code: str, cache: Dict[str, dict]) -> str:
    normalized = _norm_for_match(text)
    if not normalized:
        return ""

    entries = cache.get(code, {}).get("entries", [])

    content_hits = []
    for entry in entries:
        token = entry["content_norm"]
        if token and token in normalized:
            content_hits.append((normalized.find(token), -len(token), -entry["score"], entry["id"]))
    if content_hits:
        content_hits.sort()
        return content_hits[0][3]

    category_hits = []
    for entry in entries:
        token = entry["category_norm"]
        if token and token in normalized:
            category_hits.append((normalized.find(token), entry["category"]))
    if category_hits:
        category_hits.sort()
        return _pick_category_default(code, category_hits[0][1], cache)
    return ""


def _match_alias_option(text: str, code: str, cache: Dict[str, dict]) -> str:
    if code == "ren":
        if "违反操作规程" in text:
            return _pick_content_default("ren", "违反操作规程", cache)
        if "不听从指挥" in text:
            return _pick_content_default("ren", "不听从指挥", cache)
        if "违章驾驶" in text:
            return _pick_content_default("ren", "违章驾驶机动车", cache)
        if "忽视警告" in text or "警告标志" in text or "警告信号" in text:
            return _pick_content_default("ren", "忽视警告标志、警告信号", cache)
        if "使用不安全设备" in text:
            return _pick_category_default("ren", "使用不安全设备", cache)
        if "忽视防护用品" in text or "防护用品" in text:
            return _pick_category_default("ren", "忽视防护用品", cache)
        if any(keyword in text for keyword in ["操作错误", "忽视安全", "忽视警告"]):
            return _pick_content_default("ren", "违反操作规程", cache)
        if "安全装置失效" in text:
            return _pick_category_default("ren", "造成安全装置失效", cache)
    elif code == "ji":
        if "使用不牢固的设施" in text or "使用不安全设备" in text:
            return _pick_content_default("ji", "机械强度不够", cache)
        if "安全装置堵塞、失灵" in text:
            return _pick_category_default("ji", "防护不当", cache)
        if "漏火" in text:
            return _pick_content_default("ji", "电火花", cache)
        if "未接地" in text:
            return _pick_content_default("ji", "(电气)未接地绝缘不良", cache)
        if "触电" in text:
            return _pick_content_default("ji", "带电部位裸露", cache)
        if "未接地" in text or "绝缘不良" in text or "漏电" in text or "短路" in text or "电危害" in text:
            return _pick_category_default("ji", "电危害", cache)
        if "标志" in text:
            return _pick_category_default("ji", "标志标识缺陷", cache)
        if "个体防护" in text:
            return _pick_category_default("ji", "个体防护装备存在缺陷", cache)
        if "安全装置失效" in text:
            return _pick_category_default("ji", "防护不当", cache)
    elif code == "huan":
        if "作业场所空气不良" in text:
            return _pick_content_default("huan", "作业场所空气不良", cache)
        if "噪声" in text:
            return ""
        if "安全通道缺陷" in text or "通道缺陷" in text:
            return _pick_content_default("huan", "安全通道缺陷", cache)
        if "安全出口缺陷" in text:
            return _pick_content_default("huan", "安全出口缺陷", cache)
        if "场所狭窄" in text:
            return _pick_content_default("huan", "场所狭窄", cache)
        if "作业场所杂乱" in text:
            return _pick_content_default("huan", "作业场所杂乱", cache)
        if "通道" in text or "出口" in text:
            return _pick_category_default("huan", "出口、通道", cache)
        if "作业场所" in text or "场所狭窄" in text or "杂乱" in text:
            return _pick_category_default("huan", "作业场所", cache)
    elif code == "guan":
        if "隐患" in text:
            return _pick_category_default("guan", "隐患", cache)
        if "制度" in text:
            return _pick_category_default("guan", "制度", cache)
        if "培训" in text:
            return _pick_category_default("guan", "安全培训", cache)
        if "应急" in text:
            return _pick_category_default("guan", "应急管理", cache)
        if "风控" in text or "风险分级" in text:
            return _pick_category_default("guan", "风控", cache)
        if "投入" in text or "经费" in text:
            return _pick_category_default("guan", "安全投入", cache)
        if "人员" in text:
            return _pick_category_default("guan", "人员", cache)
    return ""


def _select_option_from_text(raw_text: str, code: str, cache: Dict[str, dict]) -> str:
    text = _to_text(raw_text)
    if not text:
        return ""
    if "否" in text and "是" not in text:
        return ""

    if "->" in text or "=>" in text:
        tail_text = re.split(r"->|=>", text)[-1].strip()
        if tail_text and tail_text != text:
            option_id = _match_exact_or_category(tail_text, code, cache) or _match_alias_option(tail_text, code, cache)
            if option_id:
                return option_id
            return ""

    return _match_exact_or_category(text, code, cache) or _match_alias_option(text, code, cache)


def _select_options_from_text(raw_text: str, code: str, cache: Dict[str, dict]) -> List[str]:
    text = _to_text(raw_text)
    if not text:
        return []
    if "否" in text and "是" not in text:
        return []

    segments = [segment.strip() for segment in re.split(r"[；;]+", text) if _to_text(segment)]
    if not segments:
        segments = [text]

    expanded_segments: List[str] = []
    for segment in segments:
        if "->" in segment:
            left, right = segment.split("->", 1)
            left = left.strip()
            right_parts = [part.strip() for part in right.split("/") if _to_text(part)]
            if len(right_parts) > 1:
                for part in right_parts:
                    expanded_segments.append(f"{left} -> {part}")
                continue
        if "->" not in segment and "/" in segment:
            parts = [part.strip() for part in segment.split("/") if _to_text(part)]
            if len(parts) > 1:
                expanded_segments.extend(parts)
                continue
        expanded_segments.append(segment)

    selected: List[str] = []
    for segment in expanded_segments:
        option_id = _select_option_from_text(segment, code, cache)
        if option_id and option_id not in selected:
            selected.append(option_id)

    if not selected:
        option_id = _select_option_from_text(text, code, cache)
        if option_id:
            selected.append(option_id)

    return selected


def _join_option_ids(option_ids: List[str]) -> str:
    clean = []
    seen = set()
    for option_id in option_ids:
        text = _to_text(option_id)
        if text and text not in seen:
            clean.append(text)
            seen.add(text)
    return "||".join(clean)


def parse_company_import_workbook(file_storage, cache: Dict[str, dict]) -> Tuple[List[dict], dict]:
    stream = getattr(file_storage, "stream", file_storage)
    try:
        stream.seek(0)
    except Exception:
        pass
    raw = stream.read()
    filename = _to_text(getattr(file_storage, "filename", ""))
    workbook = _load_import_workbook(raw, filename)
    imported_companies: List[dict] = []
    total_rows = 0
    mapped_cells = 0
    details = []

    for worksheet in workbook.worksheets:
        header_row, layout = _find_import_header_layout(worksheet)
        if not header_row:
            continue

        company_name = _sheet_company_name(worksheet, header_row)
        raw_issues = []
        for row_idx in range(header_row + 1, worksheet.max_row + 1):
            desc = _to_text(worksheet.cell(row_idx, layout["desc"]).value)
            raw_ren = _to_text(worksheet.cell(row_idx, layout["ren"]).value)
            raw_ji = _to_text(worksheet.cell(row_idx, layout["ji"]).value)
            raw_huan = _to_text(worksheet.cell(row_idx, layout["huan"]).value)
            raw_guan = _to_text(worksheet.cell(row_idx, layout["guan"]).value)

            if not any([desc, raw_ren, raw_ji, raw_huan, raw_guan]):
                continue

            ren_ids = _select_options_from_text(raw_ren, "ren", cache)
            ji_ids = _select_options_from_text(raw_ji, "ji", cache)
            huan_ids = _select_options_from_text(raw_huan, "huan", cache)
            guan_ids = _select_options_from_text(raw_guan, "guan", cache)

            issue = {
                "desc": desc,
                "ren": _join_option_ids(ren_ids),
                "ji": _join_option_ids(ji_ids),
                "huan": _join_option_ids(huan_ids),
                "guan": _join_option_ids(guan_ids),
            }
            mapped_cells += len(ren_ids) + len(ji_ids) + len(huan_ids) + len(guan_ids)
            raw_issues.append(issue)

        if not raw_issues:
            continue

        total_rows += len(raw_issues)
        details.append({"sheet": _to_text(worksheet.title), "company": company_name, "rows": len(raw_issues)})
        issues = raw_issues[:MAX_ISSUES_PER_COMPANY]
        if len(issues) < INITIAL_ISSUE_ROWS:
            issues.extend(blank_issue() for _ in range(INITIAL_ISSUE_ROWS - len(issues)))

        imported_companies.append({"name": company_name, "issues": issues})

    summary = {"company_count": len(imported_companies), "row_count": total_rows, "mapped_cells": mapped_cells, "details": details}
    return imported_companies, summary
