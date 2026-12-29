/* Hourly demand audit. Plain JavaScript, no network or storage access. */
(function (root) {
  'use strict';
  const MAX_BYTES = 2 * 1024 * 1024, MAX_ROWS = 50000, MAX_ISSUES = 250;
  const HOUR = 3600000;
  const header = 'region,actual_time,forecast_time,actual_mw,forecast_mw';
  const example = (...rows) => [header, ...rows, ''].join('\n');
  const samples = Object.freeze({
    clean: example(
      'Demo,2025-11-02T00:00-04:00,2025-11-02T04:00Z,100,98',
      'Demo,2025-11-02T01:00-04:00,2025-11-02T05:00Z,110,113',
      'Demo,2025-11-02T01:00-05:00,2025-11-02T06:00Z,114,115',
      'Demo,2025-11-02T02:00-05:00,2025-11-02T07:00Z,98,100'
    ),
    mismatch: example(
      'Demo,2025-07-01T01:00Z,2025-07-01T02:00Z,100,98',
      'Demo,2025-07-01T02:00Z,2025-07-01T03:00Z,108,105',
      'Demo,2025-07-01T03:00Z,2025-07-01T04:00Z,104,102'
    ),
    gaps: example(
      'Demo,2025-07-01T01:00Z,2025-07-01T01:00Z,100,98',
      'Demo,2025-07-01T03:00Z,2025-07-01T03:00Z,108,105',
      'Demo,2025-07-01T03:00Z,2025-07-01T03:00Z,104,102',
      'Demo,2025-07-01T04:00Z,2025-07-01T04:00Z,,invalid'
    ),
    ambiguous: example(
      'Demo,2025-11-02T01:00,2025-11-02T05:00Z,110,113',
      'Demo,2025-11-02T01:00,2025-11-02T06:00Z,114,115'
    )
  });

  // One physical line per record keeps line numbers usable in a text editor.
  function fields(text, line) {
    const cells = [];
    let value = '', quoted = false, closed = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (quoted) {
        if (c !== '"') value += c;
        else if (text[i + 1] === '"') { value += '"'; i++; }
        else { quoted = false; closed = true; }
      } else if (c === ',') {
        if (cells.length >= 63) throw Error('Use at most 64 columns.');
        cells.push(value.trim());
        value = '';
        closed = false;
      } else if (closed) {
        if (c !== ' ' && c !== '\t') throw Error('Unexpected text after a quote on line ' + line + '.');
      } else if (c === '"') {
        if (value.trim()) throw Error('Unexpected quote on line ' + line + '.');
        value = '';
        quoted = true;
      } else value += c;
    }
    if (quoted) throw Error('Unclosed quote on line ' + line + '. Keep each record on one line.');
    cells.push(value.trim());
    return cells;
  }

  function read(csv) {
    if (typeof csv !== 'string') throw Error('Supply CSV text.');
    if (csv.length > MAX_BYTES || new TextEncoder().encode(csv).length > MAX_BYTES)
      throw Error('Choose a CSV of 2 MiB or less.');
    if (/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f\ufffd]/.test(csv))
      throw Error('Use a UTF-8 CSV without control characters.');
    const rows = [];
    let columns, shared;
    let line = 0;
    for (const match of csv.replace(/^\uFEFF/, '').matchAll(/([^\r\n]*)(?:\r\n|\r|\n|$)/g)) {
      line++;
      if (!match[1].trim()) continue;
      if (match[1].length > 8192) throw Error('Line ' + line + ' exceeds 8,192 characters.');
      const cells = fields(match[1], line);
      if (!columns) {
        columns = cells.map(x => x.toLowerCase());
        const has = x => columns.includes(x);
        if (has('') || new Set(columns).size !== columns.length)
          throw Error('Use a unique, nonempty name for each column.');
        shared = has('hour_ending_utc');
        if (!['region', 'actual_mw', 'forecast_mw'].every(has) ||
            (shared ? has('actual_time') || has('forecast_time') : !has('actual_time') || !has('forecast_time')))
          throw Error('Include region, actual_mw, forecast_mw and either actual_time and forecast_time or hour_ending_utc.');
        continue;
      }
      if (rows.length >= MAX_ROWS) throw Error('Use at most 50,000 data rows.');
      if (cells.length !== columns.length) throw Error('Column count differs from the header on line ' + line + '.');
      const get = name => cells[columns.indexOf(name)];
      const region = get('region');
      if (!region || region.length > 80 || /[\t\u202a-\u202e\u2066-\u2069]/.test(region))
        throw Error('Provide a region of 1–80 printable characters on line ' + line + '.');
      rows.push({ line, region, actual: get('actual_mw'), forecast: get('forecast_mw'),
        a: get(shared ? 'hour_ending_utc' : 'actual_time'),
        f: get(shared ? 'hour_ending_utc' : 'forecast_time') });
    }
    if (!rows.length) throw Error('Include a header and at least one data row.');
    return { rows, shared };
  }

  // Parse calendar fields before applying the offset. Date.parse rolls some invalid dates forward.
  function hour(text, basis) {
    const match = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::00(?:\.0{1,9})?)?(Z|([+-])(\d{2}):(\d{2}))$/i.exec(text);
    if (!match) return null;
    const [, year, month, day, h, m, zone, sign, zh, zm] = match;
    if (+year < 100 || +h > 23 || +m > 59 || zone === '-00:00' || +zm > 59 || +zh > 14 || (+zh === 14 && +zm)) return null;
    const time = Date.UTC(+year, +month - 1, +day, +h, +m);
    const date = new Date(time);
    if (date.getUTCFullYear() !== +year || date.getUTCMonth() !== +month - 1 || date.getUTCDate() !== +day) return null;
    const offset = sign ? (sign === '-' ? -1 : 1) * (+zh * 60 + +zm) : 0;
    const utc = (time - offset * 60000) / HOUR;
    return Number.isInteger(utc) ? utc - (basis === 'end' ? 1 : 0) : null;
  }

  function audit(csv, { actualBasis = 'unknown', forecastBasis = 'unknown' } = {}) {
    const { rows, shared } = read(csv);
    for (const basis of [actualBasis, forecastBasis]) {
      if (!['start', 'end', 'unknown'].includes(basis)) throw Error('Select start, end or unknown for both time labels.');
      if (shared && basis === 'start') throw Error('hour_ending_utc is an end label. Confirm both as end or supply separate time columns.');
    }
    const unknown = actualBasis === 'unknown' || forecastBasis === 'unknown';
    const summary = { rows: rows.length, regions: 0, aligned: 0, mae: null, missingHours: 0, duplicates: 0,
      missingValues: 0, invalidValues: 0, invalidTimes: 0, oneHourShifts: 0, otherShifts: 0,
      unknownBasis: unknown ? rows.length : 0, issues: 0 };
    const regions = new Map(), issues = [], pairs = [], byRegion = [];
    function issue(row, code, message) {
      summary.issues++;
      if (issues.length < MAX_ISSUES) issues.push({ line: row.line, region: row.region, code, message });
    }
    if (unknown) issue(rows[0], 'unknown_basis', 'Confirm both interval labels from the source before comparing values. Hour checks use the original timestamps.');
    function number(row, field) {
      const text = row[field];
      if (text === '') {
        summary.missingValues++;
        issue(row, 'missing_value', 'Supply the missing ' + field + ' MW value.');
        return null;
      }
      const n = Number(text);
      if (!/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/.test(text) ||
          !Number.isFinite(n) || Math.abs(n) > Number.MAX_SAFE_INTEGER ||
          (n === 0 && /[1-9]/.test(text.split(/[eE]/)[0]))) {
        summary.invalidValues++;
        issue(row, 'invalid_value', 'Check the ' + field + ' MW value. Use a finite decimal within numeric range.');
        return null;
      }
      return n;
    }
    function timestamp(row, text, basis, name) {
      const t = hour(text, unknown ? 'unknown' : basis);
      if (t === null) {
        summary.invalidTimes++;
        issue(row, 'invalid_time', 'Check ' + name + '. Use a valid date and time with Z or a numeric offset on a whole UTC hour.');
      }
      return t;
    }
    function index(map, t, row) {
      if (t === null) return;
      const previous = map.get(t);
      if (previous) previous.push(row);
      else map.set(t, [row]);
    }
    for (const row of rows) {
      if (!regions.has(row.region)) regions.set(row.region, { rows: [], a: new Map(), f: new Map() });
      const group = regions.get(row.region);
      group.rows.push(row);
      row.actual = number(row, 'actual');
      row.forecast = number(row, 'forecast');
      row.a = timestamp(row, row.a, actualBasis, shared ? 'hour_ending_utc' : 'actual_time');
      row.f = shared ? row.a : timestamp(row, row.f, forecastBasis, 'forecast_time');
      index(group.a, row.a, row);
      index(group.f, row.f, row);
      if (unknown || row.a === null || row.f === null || row.a === row.f) continue;
      const diff = row.f - row.a, distance = Math.abs(diff);
      summary[distance === 1 ? 'oneHourShifts' : 'otherShifts']++;
      issue(row, distance === 1 ? 'one_hour_shift' : 'other_shift',
        'The forecast interval starts ' + distance + (distance === 1 ? ' hour' : ' hours') +
        (diff > 0 ? ' later' : ' earlier') + ' than the actual interval. Check both source labels.');
    }
    let total = 0;
    for (const [region, group] of regions) {
      // Merge gaps without expanding long date ranges or counting common gaps twice.
      const times = [...new Set([...group.a.keys(), ...group.f.keys()])].sort((a, b) => a - b);
      const prev = { a: null, f: null };
      const gaps = [];
      for (const t of times) {
        const a = group.a.get(t) || [], f = group.f.get(t) || [];
        const copies = Math.max(a.length, f.length) - 1;
        if (copies) {
          summary.duplicates += copies;
          const name = a.length > 1 && f.length > 1 ? 'actual and forecast' : a.length > 1 ? 'actual' : 'forecast';
          issue((a.length >= f.length ? a : f)[1], 'duplicate', 'Repeated ' + name + ' interval. All copies are excluded.');
        }
        for (const key of ['a', 'f']) {
          if (!group[key].has(t)) continue;
          if (prev[key] !== null && t > prev[key] + 1)
            gaps.push({ from: prev[key] + 1, to: t, row: group[key].get(t)[0], key });
          prev[key] = t;
        }
      }
      let last = -Infinity;
      for (const gap of gaps.sort((a, b) => a.from - b.from)) {
        const count = gap.to - gap.from;
        summary.missingHours += Math.max(0, gap.to - Math.max(gap.from, last));
        last = Math.max(last, gap.to);
        if (shared && gap.key === 'f') continue;
        const name = shared ? 'shared series' : gap.key === 'a' ? 'actual series' : 'forecast series';
        issue(gap.row, 'missing_hours', 'The ' + name + ' is missing ' + count +
          (count === 1 ? ' hour' : ' hours') + ' before this timestamp.');
      }
      let aligned = 0, sum = 0;
      for (const { line, a, f, actual, forecast } of group.rows) {
        if (unknown || a === null || a !== f || actual === null || forecast === null ||
            group.a.get(a).length !== 1 || group.f.get(f).length !== 1) continue;
        const gap = Math.abs(actual - forecast);
        pairs.push({ line, region, start: new Date(a * HOUR).toISOString(), actual, forecast, gap });
        sum += gap;
        aligned++;
      }
      total += sum;
      byRegion.push({ region, rows: group.rows.length, aligned, mae: aligned ? sum / aligned : null });
    }
    summary.regions = regions.size;
    summary.aligned = pairs.length;
    summary.mae = pairs.length ? total / pairs.length : null;
    return { shared, summary, issues, truncated: issues.length < summary.issues, byRegion, pairs };
  }

  const api = Object.freeze({ audit, samples });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GridAudit = api;
})(globalThis);
