"""Synthetic bills with the SAME structure/rules as real Iranian industrial gas and electricity bills,
but invented quantities. Safe for a public repository. Amounts are derived so all validation rules hold."""
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
from math import sqrt

from app.services.electricity import ElectricityBill
from app.services.gas import GasBill
from app.services.jalali import jalali_to_date


def r(x) -> D:
    return D(x).quantize(D(1), ROUND_HALF_UP)


def gas_bill(start: str, end: str, reading_prev: int, m3: int, price: D, t_price: D, past=0, debit=0,
             total_delta=0, capacity=45000) -> GasBill:
    G = r(D(m3) * price); A = r(G * D("0.10")); V = r(G * D("0.15"))
    T = r(D(m3) * t_price); VT = r(T * D("0.10"))
    comp = G + A + V + T + VT + D(past) + D(debit)
    total = (comp // 1000) * 1000 + D(total_delta)
    return GasBill(period_start=jalali_to_date(start), period_end=jalali_to_date(end), reading_prev=reading_prev,
                   reading_curr=reading_prev + m3, consumption_m3=m3, gas_price_irr=G, levy_irr=A, vat_gas_irr=V,
                   transport_irr=T, vat_transport_irr=VT, total_irr=total, past_debt_irr=D(past),
                   debit_irr=D(debit), capacity=D(capacity))


def gas_series() -> list[GasBill]:
    b1 = gas_bill("05/07/01", "05/07/16", 50_000_000, 612_340, D(17_000), D(2_300), total_delta=15_000)  # misread demo
    b2 = gas_bill("05/07/16", "05/08/01", b1.reading_curr, 705_118, D(17_010), D(2_300), debit=1_250_000)
    b3 = gas_bill("05/08/01", "05/08/16", b2.reading_curr, 689_902, D(18_030), D(2_438), past=1_900_000_000)
    return [b1, b2, b3]


def electricity_bill(kwh=(702_300, 1_684_200, 1_013_500), kvarh=1_150_000, max_demand="9420.5",
                     arrears=8_000_000_000) -> ElectricityBill:
    peak, mid, low = (D(x) for x in kwh)
    total = peak + mid + low
    tariffs = (D(46720), D(23360), D(11680)); market = D("5076.56")
    diffs = [r(q * (t - market)) for q, t in zip((peak, mid, low), tariffs)]
    jk = D(120_000)
    comps = {"standing": D(148_573), "market_credit": D(-110_000_000), "fuel": r(total * D("1351.82")),
             "jahesh_art16": r(jk * D(95_557)), "supplied_energy": D(4_100_000)}
    period = sum(diffs, D(0)) + sum(comps.values(), D(0))
    vat = r(period * D("0.10")); levy = r(period * D("0.1435")); cur = period + vat + levy
    subtotal = cur + D(arrears) + D(120)
    tot = (subtotal // 1000) * 1000
    pf = D(1 / sqrt(1 + (kvarh / float(total)) ** 2)).quantize(D("0.00000001"))
    return ElectricityBill(
        period_start=jalali_to_date("1405/07/01"), period_end=jalali_to_date("1405/08/01"),
        kwh_peak=peak, kwh_mid=mid, kwh_low=low, kwh_total=total, kvarh=D(kvarh), power_factor=pf,
        contract_kw=D(10000), allowed_kw=D(10000), max_demand_kw=D(max_demand),
        tariff_peak=tariffs[0], tariff_mid=tariffs[1], tariff_low=tariffs[2], avg_market_price=market,
        diff_peak_irr=diffs[0], diff_mid_irr=diffs[1], diff_low_irr=diffs[2], components_irr=comps,
        period_price_irr=period, vat_irr=vat, levy_irr=levy, current_bill_irr=cur, arrears_irr=D(arrears),
        debit_irr=D(120), rounding_irr=subtotal - tot, total_irr=tot, jahesh_kwh=jk, jahesh_rate=D(95_557))
