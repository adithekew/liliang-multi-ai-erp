"""Parse plain-text catalog excerpts without promoting values to verified master data."""
from __future__ import annotations
import re
from hashlib import sha256

ROW = re.compile(r'^\s*(\d+)\s+(\S+)\s+(.+)$')
TYPE = re.compile(r'\s(Liquid|Powder|Oil|Seasoning|Triacetin|Paste)\s+')
DOSAGE = re.compile(r'(\d+(?:[.,]\d+)?\s*%\s*[-–]\s*\d+(?:[.,]\d+)?\s*%|\d+(?:[.,]\d+)?\s*%\s*above|\d+(?:[.,]\d+)?\s*%|\d+(?:[.,]\d+)?)$', re.I)
HEADER = {'NO. KODE', 'PRODUK', 'NAMA', 'JENIS', 'PEMAKAIAN KOMPOSISI'}
FOOTER = re.compile(r'^(Jl\.|Tlp/Fax:|Email:)', re.I)


def parse_catalog(raw: bytes) -> dict:
    """Return candidates, source line ranges and exceptions; never infer missing rows."""
    lines = raw.decode('utf-8-sig').splitlines()
    rows, issues = [], []
    current = []

    def flush():
        if not current:
            return
        first, last = current[0][0], current[-1][0]
        quote = '\n'.join(line for _, line in current)
        flat = ' '.join(quote.split())
        head = ROW.match(flat)
        if not head:
            issues.append({'line_start': first, 'line_end': last, 'reason': 'unparsed row'})
            current.clear()
            return
        number, code, body = head.groups()
        kind, dosage = TYPE.search(body), DOSAGE.search(body)
        if not kind or not dosage or kind.end() >= dosage.start():
            issues.append({'line_start': first, 'line_end': last, 'reason': 'missing or ambiguous type/application/dosage'})
            current.clear()
            return
        name = body[:kind.start()].strip()
        application = body[kind.end():dosage.start()].strip()
        if not name or not application:
            issues.append({'line_start': first, 'line_end': last, 'reason': 'empty name/application'})
            current.clear()
            return
        raw_dosage = dosage.group(0)
        flags = []
        if '%' not in raw_dosage:
            flags.append('DOSAGE_UNIT_UNSPECIFIED')
        if 'above' in raw_dosage.lower():
            flags.append('OPEN_ENDED_DOSAGE')
        rows.append({'row_number': int(number), 'product_code': code,
                     'product_name': name, 'product_type': kind.group(1),
                     'application_raw': application, 'composition_column_raw': raw_dosage,
                     'line_start': first, 'line_end': last, 'source_quote': quote,
                     'flags': flags, 'review_status': 'PENDING'})
        current.clear()

    for index, line in enumerate(lines, 1):
        value = line.strip()
        if not value:
            continue
        if value in HEADER or FOOTER.match(value):
            flush()
            continue
        if ROW.match(value):
            flush()
        if current or ROW.match(value):
            current.append((index, line))
        else:
            issues.append({'line_start': index, 'line_end': index, 'reason': 'unassigned text'})
    flush()
    from collections import Counter
    numbers = Counter(r['row_number'] for r in rows)
    codes = Counter(r['product_code'] for r in rows)
    for row in rows:
        if numbers[row['row_number']] > 1:
            row['flags'].append('DUPLICATE_ROW_NUMBER')
        if codes[row['product_code']] > 1:
            row['flags'].append('DUPLICATE_PRODUCT_CODE')
    return {'source_sha256': sha256(raw).hexdigest(), 'source_format': 'TEXT_EXCERPT',
            'rows': rows, 'issues': issues, 'technical_status': 'NOT_REVIEWED'}
