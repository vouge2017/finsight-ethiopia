/*
 * FinSight Analytics — explainable ratio & growth engine (M2).
 * Every calculation returns a structured explanation object:
 *   { value, formatted, formula, inputs, period_span, comparability_warnings, cagr?, years_span? }
 * Deterministic only: no language model involved in any computation.
 * Works in browser (globalThis.FinSightAnalytics) and Node (module.exports).
 */
(function (root) {
  'use strict';

  function isNull(v) { return v === null || v === undefined || v === '' || (typeof v === 'number' && isNaN(v)); }
  function num(v) { return isNull(v) ? null : Number(v); }
  function yearStart(year) {
    const m = String(year || '').match(/(\d{4})/);
    return m ? parseInt(m[1], 10) : null;
  }
  function fmtPct(v, digits) {
    if (isNull(v)) return '—';
    return (Number(v) >= 0 ? '' : '') + Number(v).toFixed(digits === undefined ? 1 : digits) + '%';
  }

  const META = {
    roa:   { label: 'ROA (Return on Average Assets)', formula: 'ROA = Net Profit / Average Assets * 100', unit: '%' },
    roe:   { label: 'ROE (Return on Average Equity)', formula: 'ROE = Net Profit / Average Equity * 100', unit: '%' },
    cti:   { label: 'Cost-to-Income Ratio', formula: 'CTI = Operating Expenses / (Net Interest Income + Non-Interest Income) * 100', unit: '%' },
    ldr:   { label: 'Loan-to-Deposit Ratio', formula: 'LDR = Net Loans / Total Deposits * 100', unit: '%' },
    dep_per_branch: { label: 'Deposit per Branch', formula: 'Deposit per Branch = Total Deposits (ETB M) / Number of Branches', unit: 'ETB M' },
    dep_per_employee: { label: 'Deposit per Employee', formula: 'Deposit per Employee = Total Deposits (ETB M) / Employees', unit: 'ETB M' },
    dep_per_customer: { label: 'Deposit per Customer', formula: 'Deposit per Customer = Total Deposits (ETB M) * 1,000,000 / (Customers (000s) * 1,000)', unit: 'ETB' },
    digital_penetration: { label: 'Digital Penetration', formula: 'Digital Penetration = Digital Users (000s) / Customers (000s) * 100', unit: '%' },
    peer_share: { label: 'Peer Share', formula: 'Peer Share = Institution Value / Sum of Peer Values * 100', unit: '%' }
  };

  function ratio(metric, numerator, denominator, opts) {
    opts = opts || {};
    const meta = META[metric] || { label: metric, formula: opts.formula || metric, unit: opts.unit || '' };
    const n = num(numerator), d = num(denominator);
    const warnings = [...(opts.comparability_warnings || [])];
    const inputs = { numerator: n, denominator: d, ...(opts.extra_inputs || {}) };
    const result = {
      metric, label: meta.label, value: null, formatted: '—',
      formula: meta.formula, inputs, period_span: opts.period_span || null,
      comparability_warnings: warnings
    };
    if (n === null || d === null) {
      warnings.push('Missing input value(s); result suppressed (null, not zero).');
      return result;
    }
    if (d === 0) {
      warnings.push('Denominator is zero; result undefined.');
      return result;
    }
    let value;
    if (metric === 'dep_per_branch' || metric === 'dep_per_employee') value = n / d;
    else if (metric === 'dep_per_customer') {
      // deposits in ETB millions, customers in thousands -> ETB per customer = deposits*1e6 / (customers_k*1e3)
      value = (n * 1000) / d;
    } else value = (n / d) * 100;
    result.value = value;
    result.formatted = (meta.unit === '%') ? fmtPct(value, opts.digits === undefined ? 1 : opts.digits)
      : (meta.unit === 'ETB M' ? value.toFixed(1) + 'M' : value.toFixed(0));
    return result;
  }

  function growth(metric, current, previous, currentYear, previousYear, opts) {
    opts = opts || {};
    const c = num(current), p = num(previous);
    const warnings = [...(opts.comparability_warnings || [])];
    const cs = yearStart(currentYear), ps = yearStart(previousYear);
    const gap = (cs !== null && ps !== null) ? cs - ps : null;
    const result = {
      metric, label: `${metric} growth`, value: null, formatted: '—',
      formula: 'YoY growth = (Current - Previous) / Previous * 100',
      inputs: { current: c, previous: p, current_year: currentYear || null, previous_year: previousYear || null },
      period_span: gap, comparability_warnings: warnings,
      cagr: null, years_span: gap
    };
    if (c === null || p === null) {
      warnings.push('Missing input value(s); growth suppressed (null, not zero).');
      return result;
    }
    if (p === 0) {
      warnings.push('Previous-period value is zero; growth undefined.');
      return result;
    }
    if (gap === null) {
      warnings.push('Fiscal-year labels not parseable; growth suppressed.');
      return result;
    }
    if (gap !== 1) {
      // Non-consecutive fiscal years: do NOT present a multi-year jump as 1-year YoY.
      warnings.push(`Non-consecutive fiscal years (${previousYear} -> ${currentYear}, gap = ${gap} years). YoY growth suppressed; CAGR over ${gap} years exposed instead.`);
      if (gap > 0 && c >= 0 && p > 0) {
        const cagr = (Math.pow(c / p, 1 / gap) - 1) * 100;
        result.cagr = cagr;
        result.formatted = `YoY: — (CAGR ${gap}y: ${cagr.toFixed(1)}%)`;
      }
      return result;
    }
    const value = ((c - p) / p) * 100;
    result.value = value;
    result.formatted = fmtPct(value, opts.digits === undefined ? 1 : opts.digits);
    return result;
  }

  const api = { ratio, growth, yearStart, num, isNull, fmtPct, META };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.FinSightAnalytics = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
