"""Industrial electricity bill (Iranian regional-company layout with 'ma-be-tafavot' settlement).

Units: energy kWh, reactive kVArh, demand kW, money IRR. All amounts and rates below come from one
sample bill; verify rates/rules against current official regulation before relying on estimates.
NOTE: bilateral/exchange energy purchase prices are NOT on this bill, so bill cost per kWh is
not the full electricity cost.
"""
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal as D
from math import sqrt

from app.services.recommendations import RecommendationData
from app.services.validation import RuleResult, _close

Z = D(0)


@dataclass(frozen=True)
class ElectricityBill:
    period_start: date
    period_end: date
    kwh_peak: D
    kwh_mid: D
    kwh_low: D
    kwh_total: D
    kvarh: D
    power_factor: D
    contract_kw: D
    allowed_kw: D
    max_demand_kw: D
    tariff_peak: D            # IRR/kWh (regulated TOU tariff)
    tariff_mid: D
    tariff_low: D
    avg_market_price: D       # IRR/kWh, متوسط نرخ بازار
    diff_peak_irr: D          # مابه‌التفاوت اجرای مقررات by band
    diff_mid_irr: D
    diff_low_irr: D
    components_irr: dict      # other lines of 'بهای برق دوره' (signed): fuel, jahesh, standing, credits...
    period_price_irr: D       # بهای برق دوره
    vat_irr: D
    levy_irr: D               # عوارض برق
    current_bill_irr: D       # بهای صورتحساب دوره جاری
    arrears_irr: D            # معوقات
    debit_irr: D              # بدهکاری/بستانکاری
    rounding_irr: D           # کسر هزار ریال
    total_irr: D
    jahesh_kwh: D = Z
    jahesh_rate: D = Z

    @property
    def days(self) -> int:
        return (self.period_end - self.period_start).days


def validate_electricity_bill(b: ElectricityBill) -> list[RuleResult]:
    out = []
    s = b.kwh_peak + b.kwh_mid + b.kwh_low
    out.append(RuleResult("TOU_SUM_EQ_TOTAL", s == b.kwh_total, b.kwh_total, s, Z, "block"))
    pf = 1 / D(sqrt(1 + float(b.kvarh / b.kwh_total) ** 2))
    out.append(RuleResult("PF_FROM_KVARH", abs(pf - b.power_factor) <= D("0.0002"), pf, b.power_factor, D("0.0002"), "warn"))
    for code, kwh, tariff, diff in (("PEAK", b.kwh_peak, b.tariff_peak, b.diff_peak_irr),
                                    ("MID", b.kwh_mid, b.tariff_mid, b.diff_mid_irr),
                                    ("LOW", b.kwh_low, b.tariff_low, b.diff_low_irr)):
        e = kwh * (tariff - b.avg_market_price)
        out.append(RuleResult(f"DIFF_EQ_TARIFF_MINUS_MARKET:{code}", _close(e, diff, D("0.00001"), D("1")), e, diff, D("0.00001"), "warn"))
    parts = (b.diff_peak_irr + b.diff_mid_irr + b.diff_low_irr + sum(b.components_irr.values(), Z))
    out.append(RuleResult("PERIOD_PRICE_SUM", _close(parts, b.period_price_irr, D(0), D("5")), parts, b.period_price_irr, D("5"), "block"))
    out.append(RuleResult("VAT_10_PCT", _close(b.vat_irr, b.period_price_irr * D("0.10"), D(0), D("2")), b.period_price_irr * D("0.10"), b.vat_irr, D("2"), "warn"))
    cur = b.period_price_irr + b.vat_irr + b.levy_irr
    out.append(RuleResult("CURRENT_BILL_SUM", _close(cur, b.current_bill_irr, D(0), D("5")), cur, b.current_bill_irr, D("5"), "block"))
    tot = b.current_bill_irr + b.arrears_irr + b.debit_irr - b.rounding_irr
    out.append(RuleResult("TOTAL_RECONCILES", abs(tot - b.total_irr) <= D(1000), tot, b.total_irr, D(1000), "block"))
    out.append(RuleResult("DEMAND_WITHIN_ALLOWED", b.max_demand_kw <= b.allowed_kw, b.allowed_kw, b.max_demand_kw, Z, "warn"))
    if b.jahesh_kwh:
        e = b.jahesh_kwh * b.jahesh_rate
        amt = b.components_irr.get("jahesh_art16", Z)
        out.append(RuleResult("JAHESH_QTY_X_RATE", _close(e, amt, D("0.00001"), D(5)), e, amt, D("0.00001"), "warn"))
    return out


@dataclass(frozen=True)
class ElecAssumptions:
    shift_fraction: D = D("0.10")      # share of peak kWh assumed movable to the low band
    demand_headroom_alert: D = D("0.10")


def electricity_bill_recommendations(b: ElectricityBill, a: ElecAssumptions = ElecAssumptions()
                                     ) -> list[RecommendationData]:
    out: list[RecommendationData] = []
    month = D(30) / D(b.days)
    # 1) Peak -> low shift (regulated-tariff spread; same spread applies to the settlement line)
    spread = b.tariff_peak - b.tariff_low
    if spread > 0 and b.kwh_peak > 0:
        sav = (a.shift_fraction * b.kwh_peak * spread * month).quantize(D(1))
        out.append(RecommendationData(
            "PEAK_SHIFT", "جابجایی بخشی از مصرف پیک به کم‌باری",
            "هر کیلووات‌ساعت جابجاشده از پیک به کم‌باری، اختلاف نرخ تعرفه را کم می‌کند. امکان‌پذیری فرایندی (زمان‌بندی ذوب، "
            "توقف‌ها) و شرایط قرارداد دوجانبه باید بررسی شود.",
            sav, "low", {"shift_fraction_assumed": str(a.shift_fraction), "kwh_peak": str(b.kwh_peak),
                         "spread_irr_per_kwh": str(spread), "excl_vat": True,
                         "caveat": "bilateral contract price structure not on this bill"}))
    # 2) Demand headroom
    headroom = 1 - b.max_demand_kw / b.allowed_kw
    if headroom < a.demand_headroom_alert:
        out.append(RecommendationData(
            "DEMAND_HEADROOM_LOW", "حاشیه‌ی دیماند کم است",
            f"حداکثر دیماند {b.max_demand_kw} kW از {b.allowed_kw} kW مجاز؛ حاشیه حدود {(headroom*100):.1f}٪. "
            "هشدار لحظه‌ای دیماند (مثلاً در ۹۷٪) ریسک تجاوز از قدرت را کم می‌کند.",
            None, "medium", {"headroom_pct": str((headroom * 100).quantize(D("0.1"))),
                             "threshold_pct": str(a.demand_headroom_alert * 100)}))
    # 3) Production-leap (article 16) settlement: cost share vs energy share
    j = b.components_irr.get("jahesh_art16", Z)
    if j > 0 and b.jahesh_kwh > 0:
        out.append(RecommendationData(
            "JAHESH_SURCHARGE_REVIEW", "مابه‌التفاوت ماده ۱۶ جهش تولید: سهم هزینه بسیار بیشتر از سهم انرژی",
            f"این بخش {(b.jahesh_kwh / b.kwh_total * 100):.1f}٪ انرژی است ولی {(j / b.current_bill_irr * 100):.1f}٪ بهای صورتحساب جاری. "
            "علت مشمول شدن و امکان کاهش (مثلاً گواهی تولید/صرفه‌جویی که روی قبض صفر است) را با منبع رسمی بررسی کنید.",
            None, "low", {"jahesh_kwh": str(b.jahesh_kwh), "jahesh_irr": str(j), "rate_irr_per_kwh": str(b.jahesh_rate)}))
    return out


def overpayment_pattern(history: list[tuple[str, D, D]], arrears_irr: D, tol_irr: D = D(1000),
                        min_periods: int = 3) -> RecommendationData | None:
    """history = [(period, period_amount, paid_amount)]. If each recent payment exceeds the period amount
    by ~ the arrears that still shows as unpaid, arrears may be paid repeatedly but not applied."""
    hits = [p for p, amt, paid in history if abs((paid - amt) - arrears_irr) <= tol_irr]
    if len(hits) < min_periods:
        return None
    return RecommendationData(
        "UNRECONCILED_ARREARS", "پرداخت‌ها با معوقات نمایش‌داده‌شده تطبیق ندارد",
        f"در {len(hits)} دوره پرداخت دقیقاً به‌اندازه‌ی «مبلغ دوره + معوقات» بوده، اما همان معوقات هنوز بدهی نمایش داده می‌شود. "
        "حساب پرداخت‌ها را با شرکت برق تطبیق دهید.",
        arrears_irr * len(hits), "low",
        {"periods": hits, "arrears_irr": str(arrears_irr), "note": "upper bound if all were duplicate payments; unverified"})
