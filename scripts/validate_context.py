#!/usr/bin/env python3
"""Validate the public context contract offline with Python's standard library."""

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {
    'verified_public_source', 'needs_verification', 'needs_completion', 'deprecated'
}
UNRESOLVED = {'needs_verification', 'needs_completion'}
DOMAINS = {'brand', 'technology', 'evidence', 'impact', 'terminology',
           'communication', 'projects'}
CLAIM_ID = r'(?:BRAND|TECH|IMPACT|PROJECT|VERIFY|COMPLETE)-\d{3}'
ERRORS = []


def require(condition, message):
    if not condition:
        ERRORS.append(message)


def read_json(path):
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'duplicate JSON key: {key}')
            result[key] = value
        return result

    try:
        return json.loads((ROOT / path).read_text(encoding='utf-8'),
                          object_pairs_hook=unique_keys,
                          parse_constant=lambda value: (_ for _ in ()).throw(
                              ValueError(f'non-JSON constant: {value}')))
    except (OSError, ValueError) as error:
        raise ValueError(f'{path}: {error}') from error


def text_fields(record, fields, label):
    for field in fields:
        require(isinstance(record.get(field), str) and bool(record[field].strip()),
                f'{label}: missing or empty text field {field}')


def date_value(value, label):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        ERRORS.append(f'{label}: expected ISO date')
        return None
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        ERRORS.append(f'{label}: invalid date')
        return None


def dates(record, checked_field, label, as_of):
    checked = date_value(record.get(checked_field), f'{label}.{checked_field}')
    due = date_value(record.get('review_due'), f'{label}.review_due')
    if checked and due:
        require(checked <= as_of, f'{label}: check date is in the future')
        require(checked <= due <= checked + dt.timedelta(days=90),
                f'{label}: review must be within 90 days of check')
        require(as_of <= due, f'{label}: review is overdue')


def local_file(path, label):
    if not isinstance(path, str) or not path or urlsplit(path).scheme:
        ERRORS.append(f'{label}: expected repository-relative path')
        return
    target = ROOT / path
    require(not Path(path).is_absolute() and ROOT in target.resolve().parents,
            f'{label}: path must stay inside repository')
    require(target.is_file(), f'{label}: missing file {path}')


def public_url(value, label, host):
    if not isinstance(value, str):
        ERRORS.append(f'{label}: expected URL')
        return
    parsed = urlsplit(value)
    require(parsed.scheme == 'https' and parsed.hostname == host
            and parsed.username is None and parsed.password is None
            and parsed.port in (None, 443), f'{label}: expected public HTTPS URL on {host}')


def collection(document, key):
    require(isinstance(document, dict), f'{key}: expected object')
    if not isinstance(document, dict):
        return []
    require(document.get('schema_version') == '1.0', f'{key}: unknown schema version')
    records = document.get(key)
    require(isinstance(records, list), f'{key}: expected list')
    if not isinstance(records, list):
        return []
    valid = [item for item in records if isinstance(item, dict)]
    require(len(valid) == len(records), f'{key}: records must be objects')
    ids = [item.get('id') for item in valid]
    require(all(isinstance(id, str) and id for id in ids), f'{key}: IDs must be strings')
    require(len({str(id) for id in ids}) == len(ids), f'{key}: duplicate IDs')
    return valid


def references(record, field, known, label, allow_empty=False):
    refs = record.get(field)
    require(isinstance(refs, list), f'{label}.{field}: expected list')
    if not isinstance(refs, list):
        return
    require(allow_empty or bool(refs), f'{label}.{field}: must not be empty')
    require(all(isinstance(ref, str) for ref in refs), f'{label}.{field}: expected string IDs')
    require(len(set(map(str, refs))) == len(refs), f'{label}.{field}: duplicate references')
    for ref in refs:
        require(isinstance(ref, str) and ref in known, f'{label}.{field}: unknown ID {ref}')


def validate(as_of):
    # Parse every JSON file, including future additions, to reject invalid syntax.
    documents = {str(path.relative_to(ROOT)): read_json(path.relative_to(ROOT))
                 for path in ROOT.rglob('*.json')}
    context = documents['context.json']
    require(isinstance(context, dict), 'context: expected object')
    if not isinstance(context, dict):
        return
    require(context.get('schema_version') == '1.0', 'context: unknown schema version')
    text_fields(context, ['name', 'purpose', 'context_version', 'language'], 'context')
    require(bool(re.fullmatch(r'\d+\.\d+\.\d+', context.get('context_version', ''))),
            'context: invalid content version')
    require(context.get('repository') == 'https://github.com/untere-lab/Solvatten-context',
            'context: unexpected repository')
    require(context.get('canonical_branch') == 'main', 'context: unexpected canonical branch')
    require(context.get('visibility') == 'public', 'context: expected public visibility')
    dates(context, 'updated_on', 'context', as_of)
    require(set(context.get('statuses', {})) == STATUSES, 'context: status vocabulary drift')
    require(set(context.get('domains', {})) == DOMAINS, 'context: missing or unknown domain')
    require(set(context.get('registries', {})) == {'claims','sources','terminology','projects'},
            'context: registry contract drift')
    require(set(context.get('entrypoints', {})) ==
            {'humans','agents','llms','contributing','governance','changelog'},
            'context: entrypoint contract drift')
    for section in ['entrypoints', 'registries', 'domains']:
        for name, path in context.get(section, {}).items():
            local_file(path, f'context.{section}.{name}')
    authority = context.get('authority', {})
    text_fields(authority, ['scope','change_approval','evidence_meaning','consumer_rule'],
                'context.authority')
    require(context.get('privacy', {}).get('classification') == 'public_only',
            'context: expected public-only policy')
    require(bool(context.get('privacy', {}).get('excluded')), 'context: missing exclusions')
    require('signal-engine implementation and operations' in
            context.get('scope', {}).get('excludes', []), 'context: missing project boundary')
    validation = context.get('validation', {})
    require(validation.get('command') == 'python3 scripts/validate_context.py',
            'context: validation command drift')
    local_file(validation.get('implementation'), 'context.validation.implementation')

    paths = context['registries']
    sources = collection(documents[paths['sources']], 'sources')
    claims = collection(documents[paths['claims']], 'claims')
    terms = collection(documents[paths['terminology']], 'terms')
    projects = collection(documents[paths['projects']], 'projects')
    source_ids = {record['id'] for record in sources}
    claim_ids = {record['id'] for record in claims}
    source_map = {record['id']: record for record in sources}
    all_ids = [record['id'] for group in [sources,claims,terms,projects] for record in group]
    require(len(set(all_ids)) == len(all_ids), 'registry IDs must be globally unique')

    for record in sources:
        id = record['id']
        require(bool(re.fullmatch(r'SRC-[A-Z]+', id)), f'{id}: invalid source ID')
        text_fields(record, ['title','publisher','source_type','language','access_method',
                             'limitations'], id)
        require(record.get('publisher') == 'Solvatten', f'{id}: unexpected publisher')
        require(record.get('source_type') == 'first_party_public_webpage',
                f'{id}: unsupported source type')
        require(record.get('access_method') == 'web_page_text', f'{id}: unverified access method')
        public_url(record.get('url'), id, 'solvatten.org')
        locators = record.get('locators')
        require(isinstance(locators, list) and bool(locators)
                and all(isinstance(item, str) and item for item in locators),
                f'{id}: missing source locators')
        dates(record, 'accessed_on', id, as_of)

    for record in claims:
        id = record['id']
        require(bool(re.fullmatch(CLAIM_ID, id)), f'{id}: invalid claim ID')
        require(record.get('domain') in DOMAINS | {'governance'}, f'{id}: invalid domain')
        status = record.get('status')
        require(status in STATUSES, f'{id}: invalid status')
        text_fields(record, ['statement','source_locator','conditions'], id)
        require('value' in record and 'resolution' in record, f'{id}: missing contract field')
        allow_empty = status == 'needs_completion' and record.get('domain') == 'governance'
        references(record, 'source_ids', source_ids, id, allow_empty=allow_empty)
        if status in UNRESOLVED:
            require(record.get('value') is None, f'{id}: unresolved value must be null')
            text_fields(record, ['resolution'], id)
        dates(record, 'checked_on', id, as_of)
        for ref in record.get('source_ids', []):
            if ref in source_map:
                source = source_map[ref]
                require(source['accessed_on'] <= record['checked_on'],
                        f'{id}: source was accessed after claim check')
                require(record['review_due'] <= source['review_due'],
                        f'{id}: claim review exceeds source review date')

    unresolved = {record['id'] for record in claims if record.get('status') in UNRESOLVED}
    references(context, 'open_items', claim_ids, 'context', allow_empty=True)
    require(set(context.get('open_items', [])) == unresolved, 'context: open items out of sync')

    for record in terms:
        text_fields(record, ['id','sv','en','guidance'], 'term')
        references(record, 'claim_ids', claim_ids, record['id'])

    require(documents[paths['projects']].get('coverage') == 'selected_public_examples_not_complete',
            'projects: missing coverage limitation')
    for record in projects:
        id = record['id']
        text_fields(record, ['name','country'], id)
        require(record.get('record_status') in STATUSES, f'{id}: invalid record status')
        require('current_project_status' in record and
                (record['current_project_status'] is None or
                 isinstance(record['current_project_status'], str)),
                f'{id}: current status must be text or null')
        local_file(record.get('path'), id)
        references(record, 'claim_ids', claim_ids, id)
        references(record, 'source_ids', source_ids, id)
        dates(record, 'checked_on', id, as_of)

    # Topic pages must not refer to non-existent claims or files.
    for path in list(ROOT.rglob('*.md')) + [ROOT / 'llms.txt']:
        content = path.read_text(encoding='utf-8')
        label = str(path.relative_to(ROOT))
        for ref in re.findall(r'\b' + CLAIM_ID + r'\b', content):
            require(ref in claim_ids, f'{label}: unknown claim {ref}')
        for link in re.findall(r'\[[^\]]*\]\(([^)]+)\)', content):
            parsed = urlsplit(link)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            target = (path.parent / unquote(parsed.path)).resolve()
            require(ROOT in target.parents and target.is_file(),
                    f'{label}: broken or escaping local link {link}')

    if not ERRORS:
        verified = sum(record['status'] == 'verified_public_source' for record in claims)
        print(f'PASS: {len(documents)} JSON files, {len(sources)} sources, '
              f'{len(claims)} claims ({verified} verified public-source, '
              f'{len(unresolved)} unresolved), {len(terms)} terms, '
              f'{len(projects)} public project; references and local links valid '
              f'as of {as_of.isoformat()}.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--as-of', type=dt.date.fromisoformat, default=dt.date.today(),
                        help='Validation date (YYYY-MM-DD), defaults to today')
    args = parser.parse_args()
    try:
        validate(args.as_of)
    except (KeyError, TypeError, ValueError, OSError, AttributeError) as error:
        ERRORS.append(f'Invalid context contract: {error}')
    if ERRORS:
        for error in ERRORS:
            print(f'ERROR: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
