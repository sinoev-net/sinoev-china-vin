import {
  CHINA_WMI_CATALOG,
  H_PREFIX_WMIS,
  WMI_BY_CODE,
  type WmiEntry,
} from './wmi-data';

export { CHINA_WMI_CATALOG, H_PREFIX_WMIS, WMI_BY_CODE, type WmiEntry };

export const SINOEV_PUBLIC_ORIGIN = 'https://www.sinoev.net';
export const CHINA_L_VIN_PATTERN = /^L[A-HJ-NPR-Z0-9]{16}$/;
export const STANDARD_VIN_PATTERN = /^[A-HJ-NPR-Z0-9]{17}$/;

const CYRILLIC_HOMOGLYPHS: Readonly<Record<string, string>> = {
  А: 'A',
  В: 'B',
  С: 'C',
  Е: 'E',
  Н: 'H',
  К: 'K',
  М: 'M',
  О: 'O',
  Р: 'P',
  Т: 'T',
  Х: 'X',
};

const ALLOWED_VIN_CHARS = '0123456789ABCDEFGHJKLMNPRSTUVWXYZ';

const FORBIDDEN_MAP: Readonly<Record<string, readonly string[]>> = {
  O: ['0', 'D'],
  Q: ['0'],
  I: ['1', 'L', '7'],
};

const VIN_TRANSLITERATION: Readonly<Record<string, number>> = {
  A: 1, B: 2, C: 3, D: 4, E: 5, F: 6, G: 7, H: 8,
  J: 1, K: 2, L: 3, M: 4, N: 5, P: 7, R: 9,
  S: 2, T: 3, U: 4, V: 5, W: 6, X: 7, Y: 8, Z: 9,
};

const VIN_CHECK_WEIGHTS = [8, 7, 6, 5, 4, 3, 2, 10, 0, 9, 8, 7, 6, 5, 4, 3, 2] as const;

const CONFUSION_PAIRS: readonly [string, string, number][] = [
  ['Z', '7', 10], ['Z', '2', 10], ['S', '5', 10], ['B', '8', 10], ['G', '6', 10], ['D', '0', 10],
  ['U', 'V', 9], ['C', 'G', 9], ['1', '7', 9],
  ['1', 'L', 8], ['1', 'J', 8], ['E', 'F', 8], ['P', 'R', 8], ['M', 'N', 8], ['X', 'Y', 8],
  ['V', 'Y', 8], ['T', '7', 8], ['3', '8', 8], ['4', 'A', 8],
  ['0', '8', 7], ['N', 'H', 7], ['6', '8', 7], ['5', '6', 7],
];

const PAIR_SCORES = new Map<string, number>();
for (const [a, b, score] of CONFUSION_PAIRS) {
  PAIR_SCORES.set(a + b, score);
  PAIR_SCORES.set(b + a, score);
}

const RECENT_YEARS = new Set('HJKLMNPRSTV');

const MODEL_YEAR_CODES: Readonly<Record<string, number>> = {
  A: 2010, B: 2011, C: 2012, D: 2013, E: 2014, F: 2015, G: 2016, H: 2017,
  J: 2018, K: 2019, L: 2020, M: 2021, N: 2022, P: 2023, R: 2024, S: 2025,
  T: 2026, V: 2027, W: 2028, X: 2029, Y: 2030,
  '1': 2001, '2': 2002, '3': 2003, '4': 2004, '5': 2005,
  '6': 2006, '7': 2007, '8': 2008, '9': 2009,
};

export function normalizeVin(raw: string): string {
  return raw
    .normalize('NFKC')
    .replace(/[\s\u200B-\u200D\uFEFF\-·•_:/]/gu, '')
    .toUpperCase()
    .replace(/[АВСЕНКМОРТХ]/g, (ch) => CYRILLIC_HOMOGLYPHS[ch] ?? ch);
}

export function isSampleVin(vin: string): boolean {
  const n = normalizeVin(vin);
  return (
    n.startsWith('MOCK:') ||
    /^LTEST[A-HJ-NPR-Z0-9]{12}$/.test(n) ||
    /^LSAMPLE08[LMS]0(?:XXXXXX|000001|000002|000003)$/.test(n)
  );
}

export function vinCheckDigit(vin: string): string | null {
  const n = normalizeVin(vin);
  if (!STANDARD_VIN_PATTERN.test(n)) return null;
  let sum = 0;
  for (let i = 0; i < 17; i++) {
    const ch = n[i];
    const value =
      ch >= '0' && ch <= '9' ? ch.charCodeAt(0) - 48 : VIN_TRANSLITERATION[ch];
    if (value === undefined) return null;
    sum += value * VIN_CHECK_WEIGHTS[i];
  }
  const rem = sum % 11;
  return rem === 10 ? 'X' : String(rem);
}

export function isValidVinCheckDigit(vin: string): boolean {
  const expected = vinCheckDigit(vin);
  return expected !== null && normalizeVin(vin)[8] === expected;
}

export function decodeModelYear(char: string | undefined): number | null {
  if (!char) return null;
  return MODEL_YEAR_CODES[char.toUpperCase()] ?? null;
}

export interface VinSuggestionEdit {
  index: number;
  from: string;
  to: string;
  kind: 'replace' | 'swap';
}

export interface VinFixSuggestion {
  vin: string;
  edits: VinSuggestionEdit[];
  score: number;
}

export function suggestVinFixes(raw: string, max = 2): VinFixSuggestion[] {
  const vin = normalizeVin(raw);
  if (vin.length !== 17 || isSampleVin(vin)) return [];

  if (/[IOQ]/.test(vin) && /^L[A-Z0-9]{16}$/.test(vin)) {
    const positions: number[] = [];
    for (let i = 0; i < 17; i++) {
      if (vin[i] === 'I' || vin[i] === 'O' || vin[i] === 'Q') positions.push(i);
    }
    if (positions.length === 0 || positions.length > 4) return [];
    const base = vin.split('');
    for (const idx of positions) base[idx] = FORBIDDEN_MAP[vin[idx]][0];

    const candidates = new Map<string, VinFixSuggestion>();
    const add = (candidate: string, baseScore: number) => {
      if (!CHINA_L_VIN_PATTERN.test(candidate)) return;
      const edits: VinSuggestionEdit[] = [];
      for (let i = 0; i < 17; i++) {
        if (candidate[i] !== vin[i]) {
          edits.push({ index: i, from: vin[i], to: candidate[i], kind: 'replace' });
        }
      }
      if (!edits.length) return;
      const score = isValidVinCheckDigit(candidate) ? baseScore + 10 : baseScore;
      const prev = candidates.get(candidate);
      if (!prev || prev.score < score) candidates.set(candidate, { vin: candidate, edits, score });
    };
    add(base.join(''), 6);
    for (const idx of positions) {
      for (const alt of FORBIDDEN_MAP[vin[idx]] ?? []) {
        if (idx >= 11 && !/^\d$/.test(alt)) continue;
        if (idx === 8 && !/^[0-9X]$/.test(alt)) continue;
        const copy = base.slice();
        copy[idx] = alt;
        const candidate = copy.join('');
        if (isValidVinCheckDigit(candidate)) add(candidate, 9);
      }
    }
    return [...candidates.values()].sort((a, b) => b.score - a.score).slice(0, max);
  }

  if (!CHINA_L_VIN_PATTERN.test(vin) || isValidVinCheckDigit(vin)) return [];

  const wmiKnown = WMI_BY_CODE.has(vin.slice(0, 3));
  const candidates = new Map<string, VinFixSuggestion>();

  const record = (candidate: string, edits: VinSuggestionEdit[], score: number) => {
    if (!CHINA_L_VIN_PATTERN.test(candidate) || !isValidVinCheckDigit(candidate)) return;
    const prev = candidates.get(candidate);
    if (!prev || prev.score < score) candidates.set(candidate, { vin: candidate, edits, score });
  };

  for (let i = 1; i < 17; i++) {
    if ((i === 1 || i === 2) && wmiKnown) continue;
    const from = vin[i];
    for (const to of ALLOWED_VIN_CHARS) {
      if (to === from) continue;
      if (i === 8 && !/^[0-9X]$/.test(to)) continue;
      if (i >= 11 && !/^\d$/.test(to)) continue;
      const ps = PAIR_SCORES.get(from + to) ?? 0;
      if (!ps) continue;
      let score = ps;
      if (i === 9) {
        if (RECENT_YEARS.has(from) && !RECENT_YEARS.has(to)) continue;
        if (!RECENT_YEARS.has(from) && RECENT_YEARS.has(to)) score += 3;
      }
      const candidate = vin.slice(0, i) + to + vin.slice(i + 1);
      if ((i === 1 || i === 2) && WMI_BY_CODE.has(candidate.slice(0, 3))) score += 5;
      if (i === 8) score -= 2;
      if (score >= 8) record(candidate, [{ index: i, from, to, kind: 'replace' }], score);
    }
  }

  for (let i = 1; i < 16; i++) {
    const a = vin[i];
    const b = vin[i + 1];
    if (a === b || (wmiKnown && i <= 2)) continue;
    if (i >= 11 && !/^\d$/.test(b)) continue;
    if (i + 1 >= 11 && !/^\d$/.test(a)) continue;
    const candidate = vin.slice(0, i) + b + a + vin.slice(i + 2);
    if ((i === 9 || i + 1 === 9) && RECENT_YEARS.has(vin[9]) && !RECENT_YEARS.has(candidate[9])) continue;
    record(
      candidate,
      [
        { index: i, from: a, to: b, kind: 'swap' },
        { index: i + 1, from: b, to: a, kind: 'swap' },
      ],
      8,
    );
  }

  return [...candidates.values()].sort((a, b) => b.score - a.score).slice(0, max);
}

export type VinAnalysisStatus =
  | 'empty'
  | 'incomplete'
  | 'forbidden_chars'
  | 'h_prefix'
  | 'non_china'
  | 'valid_l'
  | 'check_digit_warn_l';

export interface VinOfflineAnalysis {
  normalized: string;
  status: VinAnalysisStatus;
  wmiCode: string;
  wmiEntry: WmiEntry | null;
  modelYear: number | null;
  checkDigitValid: boolean;
  expectedCheckDigit: string | null;
  actualCheckDigit: string | null;
  forbiddenChars: string[];
  suggestions: VinFixSuggestion[];
  canRunLiveCheck: boolean;
  lookupUrl: string;
}

export interface BuildSinoevUrlOptions {
  vin?: string;
  path?: string;
  utmSource?: string;
  utmMedium?: string;
  utmCampaign?: string;
  utmContent?: string;
}

function sanitizeUtmToken(value: string, fallback: string): string {
  const cleaned = value.trim().toLowerCase().replace(/[^a-z0-9_-]/g, '_');
  return cleaned || fallback;
}

export function buildSinoevVinUrl(options: BuildSinoevUrlOptions = {}): string {
  const rawPath = options.path?.trim() || '/vin';
  const normalizedPath = rawPath.startsWith('/') ? rawPath : `/${rawPath}`;
  const url = new URL(normalizedPath, SINOEV_PUBLIC_ORIGIN);
  if (options.vin) {
    const cleanVin = normalizeVin(options.vin);
    if (cleanVin) url.searchParams.set('vin', cleanVin);
  }
  url.searchParams.set('utm_source', sanitizeUtmToken(options.utmSource ?? 'npm_sdk', 'npm_sdk'));
  url.searchParams.set('utm_medium', sanitizeUtmToken(options.utmMedium ?? 'sdk', 'sdk'));
  url.searchParams.set('utm_campaign', sanitizeUtmToken(options.utmCampaign ?? 'sinoev_china_vin', 'sinoev_china_vin'));
  if (options.utmContent) {
    url.searchParams.set('utm_content', sanitizeUtmToken(options.utmContent, 'lookup'));
  }
  return url.href;
}

export function analyzeChinaVin(raw: string): VinOfflineAnalysis {
  const normalized = normalizeVin(raw);
  const wmiCode = normalized.length >= 3 ? normalized.slice(0, 3) : '';
  const wmiEntry = wmiCode ? WMI_BY_CODE.get(wmiCode) ?? null : null;
  const modelYear = normalized.length >= 10 ? decodeModelYear(normalized[9]) : null;
  const lookupUrl = buildSinoevVinUrl(normalized.length === 17 ? { vin: normalized } : {});

  if (!normalized) {
    return {
      normalized, status: 'empty', wmiCode, wmiEntry: null, modelYear: null,
      checkDigitValid: false, expectedCheckDigit: null, actualCheckDigit: null,
      forbiddenChars: [], suggestions: [], canRunLiveCheck: false, lookupUrl,
    };
  }

  const forbiddenChars = [...new Set(normalized.match(/[IOQ]/g) ?? [])];
  if (normalized.length === 17 && forbiddenChars.length > 0) {
    return {
      normalized, status: 'forbidden_chars', wmiCode, wmiEntry, modelYear,
      checkDigitValid: false, expectedCheckDigit: null, actualCheckDigit: normalized[8] ?? null,
      forbiddenChars, suggestions: suggestVinFixes(normalized), canRunLiveCheck: false, lookupUrl,
    };
  }

  if (normalized.length !== 17 || !/^[A-Z0-9]{17}$/.test(normalized)) {
    return {
      normalized, status: 'incomplete', wmiCode, wmiEntry, modelYear,
      checkDigitValid: false, expectedCheckDigit: null, actualCheckDigit: null,
      forbiddenChars, suggestions: [], canRunLiveCheck: false, lookupUrl,
    };
  }

  if (H_PREFIX_WMIS.has(wmiCode) && STANDARD_VIN_PATTERN.test(normalized)) {
    return {
      normalized, status: 'h_prefix', wmiCode, wmiEntry, modelYear,
      checkDigitValid: isValidVinCheckDigit(normalized),
      expectedCheckDigit: vinCheckDigit(normalized),
      actualCheckDigit: normalized[8],
      forbiddenChars: [], suggestions: [], canRunLiveCheck: false, lookupUrl,
    };
  }

  if (!CHINA_L_VIN_PATTERN.test(normalized) || isSampleVin(normalized)) {
    return {
      normalized, status: 'non_china', wmiCode, wmiEntry, modelYear,
      checkDigitValid: isValidVinCheckDigit(normalized),
      expectedCheckDigit: vinCheckDigit(normalized),
      actualCheckDigit: normalized[8],
      forbiddenChars: [], suggestions: [], canRunLiveCheck: false, lookupUrl,
    };
  }

  const expected = vinCheckDigit(normalized);
  const actual = normalized[8];
  const validCd = expected !== null && actual === expected;

  return {
    normalized,
    status: validCd ? 'valid_l' : 'check_digit_warn_l',
    wmiCode,
    wmiEntry,
    modelYear,
    checkDigitValid: validCd,
    expectedCheckDigit: expected,
    actualCheckDigit: actual,
    forbiddenChars: [],
    suggestions: validCd ? [] : suggestVinFixes(normalized),
    canRunLiveCheck: true,
    lookupUrl,
  };
}

export interface DetectedVinCandidate {
  vin: string;
  brand: string | null;
  prefixFamily: 'L' | 'H';
  modelYear: number | null;
  checkDigitValid: boolean;
  knownWmi: boolean;
}

export function extractChinaVinsFromText(text: string, max = 8): DetectedVinCandidate[] {
  if (!text) return [];
  const preNormalized = text
    .normalize('NFKC')
    .replace(/[АВСЕНКМОРТХ]/gu, (ch) => CYRILLIC_HOMOGLYPHS[ch] ?? ch)
    .toUpperCase();

  const matches = preNormalized.match(/(?<![A-Z0-9])[LH][A-Z0-9]{16}(?![A-Z0-9])/g) ?? [];
  const seen = new Set<string>();
  const scored: Array<DetectedVinCandidate & { rank: number }> = [];

  for (const candidate of matches) {
    if (seen.has(candidate) || isSampleVin(candidate)) continue;
    if (/^[0-9]+$/.test(candidate) || /^[A-Z]+$/.test(candidate)) continue;

    const wmi = candidate.slice(0, 3);
    const entry = WMI_BY_CODE.get(wmi) ?? null;

    if (candidate[0] === 'H') {
      if (!H_PREFIX_WMIS.has(wmi) || !STANDARD_VIN_PATTERN.test(candidate)) continue;
      seen.add(candidate);
      scored.push({
        vin: candidate, brand: entry?.brand ?? null, prefixFamily: 'H',
        modelYear: decodeModelYear(candidate[9]),
        checkDigitValid: isValidVinCheckDigit(candidate), knownWmi: true, rank: 2,
      });
      continue;
    }

    if (!CHINA_L_VIN_PATTERN.test(candidate)) continue;
    const validCd = isValidVinCheckDigit(candidate);
    const hasDigitInSerial = /\d{4}/.test(candidate.slice(11));
    if (!entry && !validCd && !hasDigitInSerial) continue;

    seen.add(candidate);
    const rank = (entry ? 4 : 0) + (validCd ? 3 : 0) + (hasDigitInSerial ? 1 : 0);
    scored.push({
      vin: candidate, brand: entry?.brand ?? null, prefixFamily: 'L',
      modelYear: decodeModelYear(candidate[9]),
      checkDigitValid: validCd, knownWmi: Boolean(entry), rank,
    });
  }

  return scored
    .sort((a, b) => b.rank - a.rank)
    .slice(0, max)
    .map(({ rank: _rank, ...rest }) => rest);
}
