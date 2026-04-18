import math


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


def _split_option_ids(raw_value: str) -> list[str]:
    raw = _to_text(raw_value)
    if not raw:
        return []
    parts = [_to_text(item) for item in raw.split("||")]
    out = []
    seen = set()
    for part in parts:
        if part and part not in seen:
            out.append(part)
            seen.add(part)
    return out


def calc_company_metrics(company: dict, option_lookup: dict, factor_fields: list[tuple[str, str]]) -> dict:
    hazard_count = 0
    danger_degree = 0.0
    risk_count = 0
    factor_scores = {code: 0.0 for _, code in factor_fields}
    factor_counts = {code: 0 for _, code in factor_fields}

    for issue in company["issues"]:
        used = bool(_to_text(issue.get("desc")))
        for _, code in factor_fields:
            option_ids = _split_option_ids(_to_text(issue.get(code)))
            if option_ids:
                used = True
                risk_count += len(option_ids)
                factor_counts[code] += len(option_ids)
                for option_id in option_ids:
                    score = _to_float(option_lookup.get(option_id, {}).get("score", 0.0))
                    factor_scores[code] += score
                    danger_degree += score
        if used:
            hazard_count += 1

    return {
        "hazard_count": hazard_count,
        "danger_degree": danger_degree,
        "risk_count": risk_count,
        "factor_scores": factor_scores,
        "factor_counts": factor_counts,
    }


def calc_issue_metrics(issue: dict, option_lookup: dict, factor_fields: list[tuple[str, str]]) -> dict:
    factor_scores = {code: 0.0 for _, code in factor_fields}
    factor_counts = {code: 0 for _, code in factor_fields}
    used = bool(_to_text((issue or {}).get("desc")))

    for _, code in factor_fields:
        option_ids = _split_option_ids(_to_text((issue or {}).get(code)))
        if option_ids:
            used = True
            factor_counts[code] += len(option_ids)
            for option_id in option_ids:
                factor_scores[code] += _to_float(option_lookup.get(option_id, {}).get("score", 0.0))

    return {
        "used": used,
        "factor_scores": factor_scores,
        "factor_counts": factor_counts,
    }


def _heat_intensity(value: float, max_value: float) -> float:
    numeric_value = max(0.0, _to_float(value))
    numeric_max = max(0.0, _to_float(max_value))
    if numeric_value <= 0 or numeric_max <= 0:
        return 0.0
    return min(1.0, numeric_value / numeric_max)


def _heat_cell(score: float, count: int, max_score: float) -> dict:
    intensity = _heat_intensity(score, max_score)
    alpha = 0.0 if intensity <= 0 else min(0.82, 0.14 + intensity * 0.52)
    return {
        "score": score,
        "count": int(count or 0),
        "intensity": intensity,
        "alpha": alpha,
        "has_value": score > 0 or count > 0,
    }


def build_company_heatmap_rows(
    companies: list[dict],
    rank_rows: list[dict],
    option_lookup: dict,
    factor_fields: list[tuple[str, str]],
) -> list[dict]:
    factor_max_scores = {code: 0.0 for _, code in factor_fields}
    raw_rows = []

    for rank_row in rank_rows:
        company_index = int(rank_row.get("company_index", 0) or 0)
        if company_index < 0 or company_index >= len(companies):
            continue

        company = companies[company_index]
        metrics = calc_company_metrics(company, option_lookup, factor_fields)
        for _, code in factor_fields:
            factor_max_scores[code] = max(factor_max_scores[code], _to_float(metrics["factor_scores"].get(code, 0.0)))

        raw_rows.append(
            {
                "company_index": company_index,
                "company_name": _to_text(company.get("name")) or f"企业{company_index + 1}",
                "rank": int(rank_row.get("rank", 0) or 0),
                "hazard_count": int(metrics.get("hazard_count", 0) or 0),
                "risk_count": int(metrics.get("risk_count", 0) or 0),
                "danger_degree": _to_float(metrics.get("danger_degree", 0.0)),
                "factor_scores": metrics.get("factor_scores", {}),
                "factor_counts": metrics.get("factor_counts", {}),
            }
        )

    heatmap_rows = []
    for row in raw_rows:
        cells = []
        for label, code in factor_fields:
            cells.append(
                {
                    "label": label,
                    "code": code,
                    **_heat_cell(
                        _to_float(row["factor_scores"].get(code, 0.0)),
                        int(row["factor_counts"].get(code, 0) or 0),
                        factor_max_scores[code],
                    ),
                }
            )

        heatmap_rows.append(
            {
                "company_index": row["company_index"],
                "company_name": row["company_name"],
                "rank": row["rank"],
                "hazard_count": row["hazard_count"],
                "risk_count": row["risk_count"],
                "danger_degree": row["danger_degree"],
                "cells": cells,
            }
        )

    return heatmap_rows


def build_issue_heatmap_rows(company: dict, option_lookup: dict, factor_fields: list[tuple[str, str]]) -> list[dict]:
    issues = company.get("issues", []) if isinstance(company, dict) else []
    if not isinstance(issues, list):
        return []

    factor_max_scores = {code: 0.0 for _, code in factor_fields}
    raw_rows = []

    for issue_index, issue in enumerate(issues, start=1):
        if not isinstance(issue, dict):
            continue

        issue_metrics = calc_issue_metrics(issue, option_lookup, factor_fields)
        if not issue_metrics["used"]:
            continue

        for _, code in factor_fields:
            factor_max_scores[code] = max(
                factor_max_scores[code],
                _to_float(issue_metrics["factor_scores"].get(code, 0.0)),
            )

        raw_rows.append(
            {
                "issue_index": issue_index,
                "issue_desc": _to_text(issue.get("desc")) or "未填写隐患描述",
                "factor_scores": issue_metrics["factor_scores"],
                "factor_counts": issue_metrics["factor_counts"],
            }
        )

    issue_rows = []
    for row in raw_rows:
        cells = []
        for label, code in factor_fields:
            cells.append(
                {
                    "label": label,
                    "code": code,
                    **_heat_cell(
                        _to_float(row["factor_scores"].get(code, 0.0)),
                        int(row["factor_counts"].get(code, 0) or 0),
                        factor_max_scores[code],
                    ),
                }
            )

        issue_rows.append(
            {
                "issue_index": row["issue_index"],
                "issue_desc": row["issue_desc"],
                "cells": cells,
            }
        )

    return issue_rows


def _judge_n_level(n_value: float) -> str:
    if n_value <= 0:
        return "低危险"
    if n_value <= 0.20:
        return "一般危险"
    if n_value <= 0.35:
        return "较高危险"
    return "高度危险"


def _n_value_sort_order(n_value: float) -> int:
    if n_value <= 0:
        return 0
    if n_value <= 0.20:
        return 1
    if n_value <= 0.35:
        return 2
    return 3


def calc_qualitative_result(metric: dict, qual_weights: dict, factor_code_to_label: dict) -> dict:
    factor_scores = metric.get("factor_scores", {})
    weighted_scores = {code: _to_float(factor_scores.get(code, 0.0)) * qual_weights[code] for code in qual_weights}
    weighted_total = sum(weighted_scores.values())

    if weighted_total > 0:
        shares = {code: weighted_scores[code] / weighted_total for code in qual_weights}
    else:
        shares = {code: 0.0 for code in qual_weights}

    n_by_factor = {code: shares[code] - qual_weights[code] for code in qual_weights}
    main_factor_code = max(n_by_factor, key=lambda code: n_by_factor[code])
    n_value = n_by_factor[main_factor_code]

    return {
        "n_value": n_value,
        "n_level": _judge_n_level(n_value),
        "n_factor_code": main_factor_code,
        "n_factor_label": factor_code_to_label.get(main_factor_code, main_factor_code),
        "n_by_factor": n_by_factor,
        "share_by_factor": shares,
        "weighted_total": weighted_total,
    }


def topsis_rank(
    companies: list[dict],
    option_lookup: dict,
    factor_fields: list[tuple[str, str]],
    qual_weights: dict,
    factor_code_to_label: dict,
) -> tuple[list[dict], list[dict]]:
    all_metrics = [calc_company_metrics(company, option_lookup, factor_fields) for company in companies]

    active_items = []
    excluded_rows = []
    for idx, company in enumerate(companies):
        metric = all_metrics[idx]
        base = {
            "company_index": idx,
            "company_name": company["name"],
            "hazard_count": metric["hazard_count"],
            "danger_degree": metric["danger_degree"],
            "risk_count": metric["risk_count"],
        }
        if metric["hazard_count"] <= 0:
            base["reason"] = "未填写隐患，不参与 TOPSIS"
            excluded_rows.append(base)
        else:
            active_items.append((metric, base))

    if not active_items:
        return [], excluded_rows

    hidden_vals = [metric["hazard_count"] for metric, _ in active_items]
    danger_vals = [metric["danger_degree"] for metric, _ in active_items]
    risk_vals = [metric["risk_count"] for metric, _ in active_items]

    max_hidden = max(hidden_vals)
    max_danger = max(danger_vals)
    pos_hidden = [max_hidden - value for value in hidden_vals]
    pos_danger = [max_danger - value for value in danger_vals]
    pos_risk = risk_vals[:]

    def norm(values: list[float]) -> float:
        return math.sqrt(sum(value * value for value in values))

    n1 = norm(pos_hidden) or 1.0
    n2 = norm(pos_danger) or 1.0
    n3 = norm(pos_risk) or 1.0
    weights = [1 / 3, 1 / 3, 1 / 3]

    weighted = []
    for idx in range(len(active_items)):
        weighted.append(
            (
                pos_hidden[idx] / n1 * weights[0],
                pos_danger[idx] / n2 * weights[1],
                pos_risk[idx] / n3 * weights[2],
            )
        )

    z_plus = tuple(max(column) for column in zip(*weighted)) if weighted else (0.0, 0.0, 0.0)
    z_minus = tuple(min(column) for column in zip(*weighted)) if weighted else (0.0, 0.0, 0.0)

    rows = []
    for idx, (metric, base) in enumerate(active_items):
        vector = weighted[idx]
        d_plus = math.sqrt(sum((vector[pos] - z_plus[pos]) ** 2 for pos in range(3)))
        d_minus = math.sqrt(sum((vector[pos] - z_minus[pos]) ** 2 for pos in range(3)))
        denom = d_plus + d_minus
        closeness = d_minus / denom if denom else 0.0
        qualitative = calc_qualitative_result(metric, qual_weights, factor_code_to_label)
        row = dict(base)
        row.update(
            {
                "closeness": closeness,
                "d_plus": d_plus,
                "d_minus": d_minus,
                "n_value": qualitative["n_value"],
                "n_level": qualitative["n_level"],
                "n_factor_label": qualitative["n_factor_label"],
            }
        )
        rows.append(row)

    rows.sort(key=lambda row: (_n_value_sort_order(row["n_value"]), -row["closeness"], row["company_name"]))
    for idx, row in enumerate(rows, start=1):
        row["rank"] = idx
    return rows, excluded_rows
