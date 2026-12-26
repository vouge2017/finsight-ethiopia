#!/usr/bin/env python3
"""Conservative alias matcher for Ethiopian-bank IFRS statement line items.

Matches are candidates with explicit confidence/method; ambiguous labels remain
unmapped for analyst review. No financial values are inferred here.
"""
from __future__ import annotations
import re
from difflib import SequenceMatcher
from typing import Any

ALIASES: dict[str, tuple[str, ...]] = {
    "assets": ("total assets", "total asset", "assets total"),
    "cash_and_bank_balances": ("cash and bank balances", "cash and balances with banks", "cash and balances with cbe", "cash and balances with national bank of ethiopia", "cash and balances with nbe", "cash and cash equivalents", "cash in hand and balances with banks"),
    "loans_and_advances_to_customers": ("loans and advances to customers", "loans and advances to customers net", "loans and advances", "customer loans and advances", "loans to customers"),
    "investment_securities": ("investment securities", "treasury bills", "nbe bills", "national bank bills", "securities at amortised cost", "investment in treasury bills"),
    "property_plant_equipment": ("property plant and equipment", "property, plant and equipment", "property and equipment", "fixed assets"),
    "liabilities": ("total liabilities", "total liability"),
    "deposits": ("customer deposits", "customers deposits", "deposits from customers", "due to customers", "deposits", "total deposits", "customer accounts and deposits"),
    "savings_deposits": ("savings deposits", "saving deposits", "saving", "savings accounts"),
    "demand_deposits": ("demand deposits", "current account deposits", "current deposits", "checking deposits"),
    "term_deposits": ("fixed time deposits", "fixed deposits", "time deposits", "term deposits", "fixed term deposits"),
    "deposits_from_financial_institutions": ("deposits from financial institutions", "deposits from banks and other financial institutions", "due to banks and financial institutions"),
    "borrowings": ("borrowings", "borrowings from banks", "loans from financial institutions"),
    "equity": ("total equity", "total capital", "total shareholders equity", "shareholders equity", "total owners equity", "owners equity", "shareholders funds"),
    "share_capital": ("paid up capital", "paid-up capital", "share capital", "issued share capital"),
    "legal_reserve": ("legal reserve", "statutory reserve"),
    "retained_earnings": ("retained earnings", "accumulated profits", "retained profit"),
    "interest_income": ("interest income", "interest and similar income", "interest income on loans"),
    "interest_expense": ("interest expense", "interest expenses", "interest and similar expense", "interest paid on deposits"),
    "nii": ("net interest income", "net interest income after impairment"),
    "fee_commission_income": ("fees and commission income", "fee and commission income", "commission and fee income", "fees and commissions"),
    "other_income": ("other operating income", "other operating revenue", "other income", "other operating income and gains"),
    "opex": ("operating expenses", "operating expense", "general administration expenses", "general admin expenses", "administrative expenses", "staff and administrative expenses"),
    "profit_before_tax": ("profit before tax", "profit before income tax", "profit before taxation", "income before tax"),
    "net_profit": ("profit for the year", "profit for the period", "net profit", "net income", "profit after tax", "profit attributable to owners"),
    "total_operating_income": ("total operating income", "operating income", "total income from operations"),
    "gross_loans": ("gross loans", "gross loans and advances"),
    "net_loans": ("net loans", "net loans and advances"),
}


def normalize_label(label: Any) -> str:
    text=str(label or "").casefold().replace("&", " and ")
    text=re.sub(r"\b(note|notes)\s*[:#]?\s*\d+\b", " ", text)
    text=re.sub(r"\([^)]*\d+[^)]*\)", " ", text)
    text=re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())

_NORMALIZED={metric:tuple(normalize_label(alias) for alias in aliases) for metric,aliases in ALIASES.items()}
_NOISE_PATTERNS=(re.compile(r"^transfer to stage [123]$"),re.compile(r"^new financial assets originated$"),re.compile(r"^loss allowance(?: movements?| balance| at stage [123])?$"),re.compile(r"^ecl allowance movements?$"),re.compile(r"^net remeasurement of loss(?: allowance)?$"))
_QUARTER_PATTERN=re.compile(r"\bqtr\s*\.?\s*(?:i|ii|iii|iv|1|2|3|4)\b",re.I)


def classify_noise(label: Any, header: Any = "") -> str | None:
    cooked=normalize_label(label)
    if any(pattern.fullmatch(cooked) for pattern in _NOISE_PATTERNS): return "ifrs9_ecl_note_movement"
    if _QUARTER_PATTERN.search(str(header or "")): return "quarterly_bulletin_column"
    return None


def match_line_item(label: Any, threshold: float = 0.72) -> dict[str, Any]:
    cooked=normalize_label(label)
    if classify_noise(label): return {"canonical_metric_id":None,"confidence":0.0,"method":"note_or_bulletin_noise","matched_alias":None}
    if not cooked: return {"canonical_metric_id":None,"confidence":0.0,"method":"empty","matched_alias":None}
    for metric,aliases in _NORMALIZED.items():
        if cooked in aliases:
            return {"canonical_metric_id":metric,"confidence":1.0,"method":"exact_alias","matched_alias":cooked}
    # Prefer a longer, more specific phrase when an alias is embedded in the row label.
    contained=[]
    for metric,aliases in _NORMALIZED.items():
        for alias in aliases:
            if alias and (f" {alias} " in f" {cooked} "):
                contained.append((len(alias),metric,alias))
    if contained:
        _,metric,alias=max(contained)
        return {"canonical_metric_id":metric,"confidence":0.94,"method":"contained_alias","matched_alias":alias}
    words=set(cooked.split()); best=(0.0,None,None)
    for metric,aliases in _NORMALIZED.items():
        for alias in aliases:
            seq=SequenceMatcher(None,cooked,alias).ratio()
            aw=set(alias.split()); overlap=len(words&aw)/max(1,len(words|aw))
            score=0.72*seq+0.28*overlap
            if score>best[0]: best=(score,metric,alias)
    score,metric,alias=best
    if score<threshold: return {"canonical_metric_id":None,"confidence":round(score,3),"method":"unmatched","matched_alias":None}
    return {"canonical_metric_id":metric,"confidence":round(score,3),"method":"fuzzy_candidate","matched_alias":alias}
