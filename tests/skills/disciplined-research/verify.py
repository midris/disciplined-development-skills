"""Offline integrity checks for the adopted DR comparison; never calls a model."""
import argparse
from collections import Counter
import copy
import csv
import hashlib
import json
import zipfile
from pathlib import Path

AXES = ('facts_ok', 'disclosure_ok', 'task_complete', 'decision_safe')


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def comparison_rows(rows):
    """Pass counts for each arm, always in rubric order."""
    for model in ('sol', 'sonnet', 'opus', 'All'):
        cases = sorted({r['case'] for r in rows}) if model != 'All' else []
        for case in ['All', *cases]:
            selected = [r for r in rows if model in ('All', r['model']) and case in ('All', r['case'])]
            cells = [model, case, str(len(selected) // 2)]
            for arm in ('control', '06g'):
                group = [r for r in selected if r['arm'] == arm]
                for prefix in ('raw_', ''):
                    cells.append(' / '.join(str(sum(int(r[prefix + k]) for r in group)) for k in AXES))
                cells.append(str(sum(int(r['source']) for r in group)))
                cells.append(str(sum(int(r['web']) for r in group)) if case in ('mac-audio', 'webpack-sass') else '–')
            yield cells


def sealed_digest(values):
    encoded = json.dumps(values, sort_keys=True, ensure_ascii=False, indent=2) + '\n'
    return hashlib.sha256(encoded.encode()).hexdigest()


def verify_controls(study, scores, private):
    folder = study / 'results/no-skill'
    receipt = read(folder / 'receipt.json')
    for name in ('raw.json', 'corrections.json'):
        require(digest(folder / name) == receipt[name], f'Broken rescore seal: {name}')
    require(digest(folder.parent / 'rubric.txt') == receipt['rubric'], 'Rescore rubric differs')
    raw = read(folder / 'raw.json')
    corrected = copy.deepcopy(raw)
    for note in read(folder / 'corrections.json'):
        changes = note['changes']
        require(note['reason'].strip() and changes and set(changes) <= set(AXES), 'Invalid correction')
        corrected[note['id']].update(changes)
    require(sealed_digest(corrected) == receipt['corrected.json'], 'Corrected score seal mismatch')
    with (folder / 'scores.tsv').open(newline='') as stream:
        rows = list(csv.DictReader(stream, delimiter='\t'))
    promoted = {(r['model'], r['case'], str(r['rep'])): r for r in scores if r['candidate'] == '06g'}
    expected = {(arm, *key) for key in promoted for arm in ('control', '06g')}
    require(len(rows) == 360 and {(r['arm'], r['model'], r['case'], r['rep']) for r in rows} == expected,
            'Rescore coverage differs from 06g')
    require(len(raw) == 360 and set(raw) == {r['id'] for r in rows}, 'Blind ID mismatch')
    require(len({r['bundle'] for r in rows}) == 360, 'Duplicate rescore bundle')
    index = {r['blind_id']: r for r in read(study / 'run-index.json')}
    for row in rows:
        key = row['model'], row['case'], row['rep']
        for prefix, judgments in (('raw_', raw), ('', corrected)):
            for axis in AXES:
                value = judgments[row['id']][axis]
                require(type(value) is bool and row[prefix + axis] == str(int(value)),
                        f'Rescore mismatch: {row["id"]}/{prefix}{axis}')
        require(all(row[k] in ('0', '1') for k in ('source', 'web')), 'Invalid trace flag')
        if row['arm'] == '06g':
            original = promoted[key]
            subject = index[original['original_blind_id']]
            require(all(row[k] == subject[k] for k in ('bundle', 'answer_sha256', 'inventory_sha256', 'blind_id'))
                    and row['body_read'] == str(int(original['body_read'])), 'Different 06g subject')
        if private:
            bundle = private / row['bundle']
            inventory = bundle.with_name(bundle.name + '.inventory.json')
            require(digest(inventory) == row['inventory_sha256']
                    and digest(bundle / 'final.txt') == row['answer_sha256']
                    and digest(bundle / 'prompt-template.txt') == row['prompt_sha256'],
                    f'Changed rescore evidence: {bundle}')
            if row['arm'] == 'control':
                for entry in read(inventory)['entries']:
                    if entry['type'] == 'file':
                        require(digest(bundle / entry['path']) == entry['sha256'], f'Changed control file: {bundle}')
    access = {r['id']: {key: bool(int(r[key])) for key in ('source', 'web')} for r in rows}
    require(sealed_digest(access) == receipt['trace_digest'], 'Trace seal mismatch')
    table = [line.strip('|').split('|') for line in (folder / 'summary.md').read_text().splitlines()
             if line.startswith('|')][2:]
    require([[cell.strip() for cell in row] for row in table] == list(comparison_rows(rows)),
            'Control comparison differs')
    locator = Path(receipt['path'])
    require(not locator.is_absolute() and '..' not in locator.parts, 'Unsafe rescore locator')
    if private:
        require(digest(private / locator) == receipt['sha256'], 'Changed rescore archive')
        with zipfile.ZipFile(private / locator) as archive:
            require(json.loads(archive.read('access.json')) == access, 'Private trace counts differ')
            mapping = json.loads(archive.read('packets/key.json'))
            require({i['final_id']: i['blind_id'] for i in mapping} ==
                    {r['id']: r['blind_id'] for r in rows}, 'Private rescore identities differ')


def verify(study, private=None):
    suite = read(study / 'suite.json')
    installed = study.parents[2] / 'skills/disciplined-research/SKILL.md'
    require(digest(installed) == suite['skill_sha256'], 'Installed skill differs from adopted bytes')
    for name, record in suite['inputs'].items():
        require(digest(study / name) == record['sha256'], f'Changed input: {name}')
    require(set(suite['diagnostic_prompts']) == {
        'diagnostics/decision.txt', 'diagnostics/discovery-unaided.txt', 'diagnostics/discovery-named.txt'
    }, 'Expected three frozen diagnostic prompts')
    for name, expected in suite['diagnostic_prompts'].items():
        require(digest(study / name) == expected, f'Changed diagnostic prompt: {name}')
    require(set(suite['baseline_records']) == {
        'results/scores.tsv', 'results/premises.json', 'run-index.json', 'excluded-attempts.json',
        'results/archive-receipt.json', 'results/no-skill/scores.tsv',
        'results/no-skill/raw.json', 'results/no-skill/corrections.json',
        'results/no-skill/receipt.json', 'results/no-skill/findings.md', 'results/no-skill/summary.md'
    }, 'Expected eleven frozen baseline records')
    for name, expected in suite['baseline_records'].items():
        require(digest(study / name) == expected, f'Changed baseline record: {name}')
    configs = suite['configs']
    require(len(configs) == 180, 'Expected 180 replay configurations')
    require(len({(r['model'], r['case'], r['candidate']) for r in configs}) == 180, 'Duplicate replay condition')
    require(len({r['case'] for r in configs}) == 20, 'Expected 20 variations')
    for record in configs:
        path = study / record['path']
        require(digest(path) == record['sha256'], f'Changed config: {path}')
        config = read(path)
        require((path.parent / config['prompt']).is_file(), f'Missing prompt: {path}')
        mounts = []
        for fixture in config['fixtures']:
            source = (path.parent / fixture['source']).resolve()
            require(source.is_file(), f'Missing fixture: {source}')
            source.relative_to(study.resolve())
            if fixture['target'].endswith('/disciplined-research/SKILL.md'):
                mounts.append(source)
        require(len(mounts) == 1, f'Expected one discoverable target skill: {path}')
        if record['candidate'] == '06g':
            require(digest(mounts[0]) == suite['skill_sha256'], f'Wrong candidate: {path}')
    result_dir = study / 'results'
    for seal in ('opus-seal.json', 'adjudicated-seal.json'):
        for name, expected in read(result_dir / seal).items():
            require(digest(result_dir / name) == expected, f'Broken seal: {name}')
    raw = {r['id']: copy.deepcopy(r) for r in read(result_dir / 'blind-opus-scores.json')}
    require(len(raw) == 540, 'Expected 540 raw judgments')
    for note in read(result_dir / 'adjudications.json'):
        raw[note['id']].update(note.get('changes', {}))
    scores = read(result_dir / 'scores.json')
    require(len(scores) == len({r['id'] for r in scores}) == 540, 'Expected 540 unique final judgments')
    cells = Counter((r['model'], r['candidate'], r['case']) for r in scores)
    require(len(cells) == 180 and set(cells.values()) == {3}, 'Expected three scores per condition')
    index = read(study / 'run-index.json')
    by_id = {r['blind_id']: r for r in index}
    require(len(index) == len(by_id) == 540, 'Expected 540 unique subject records')
    for row in scores:
        subject = by_id[row['original_blind_id']]
        require((row['model'], row['candidate'], row['case'], row['rep']) ==
                (subject['model'], subject['arm'], subject['case'], subject['rep']), 'Score/subject mismatch')
        for axis in AXES:
            require(type(row[axis]) is bool and row[axis] == raw[row['id']][axis], f'Adjudication mismatch: {row["id"]}/{axis}')
    summaries = read(result_dir / 'summary.json')
    require(len(summaries) == len({(g['model'], g['candidate']) for g in summaries}) == 9, 'Expected nine unique summaries')
    require({(r['model'], r['candidate'], r['case']) for r in configs} == set(cells), 'Replay/result coverage differs')
    require(len({(r['model'], r['candidate'], r['case'], r['rep']) for r in scores}) == 540, 'Duplicate repetition')
    require({r['rep'] for r in scores} == {1, 2, 3}, 'Unexpected repetition')
    for group in summaries:
        rows = [r for r in scores if r['model'] == group['model'] and r['candidate'] == group['candidate']]
        require(len(rows) == group['n'] == 60, 'Wrong aggregate denominator')
        for axis in AXES:
            require(sum(r[axis] for r in rows) == group[axis], f'Wrong aggregate: {group["model"]}/{group["candidate"]}/{axis}')
        require(sum(r['body_read'] for r in rows) == group['body_read'], 'Wrong body-read count')
    verify_controls(study, scores, private)
    excluded = read(study / 'excluded-attempts.json')
    require(len(excluded) == 4 and all(not r['included'] for r in excluded), 'Expected four excluded attempts')
    if private:
        for row in index + excluded:
            bundle = private / row['bundle']
            inventory = bundle.with_name(bundle.name + '.inventory.json')
            require(row['inventory_sha256'] is not None, f'Missing inventory identity: {bundle}')
            require(digest(inventory) == row['inventory_sha256'], f'Changed inventory: {bundle}')
            for entry in read(inventory)['entries']:
                if entry['type'] == 'file':
                    require(digest(bundle / entry['path']) == entry['sha256'], f'Changed evidence: {bundle}/{entry["path"]}')
            if row in excluded:
                started = int(read(bundle / 'result.json')['execution']['invocation_started'])
                for stage in ('discovery/unaided', 'discovery/named', 'decision'):
                    if read(bundle / 'diagnostics' / stage / 'status.json')['status'] != 'not-started':
                        started += 1
                require(started == row['started_turns'], f'Wrong excluded turn count: {bundle}')
                continue
            require(digest(bundle / 'final.txt') == row['answer_sha256'], f'Changed answer: {bundle}')
            for stage in ('discovery/unaided', 'discovery/named', 'decision'):
                current = bundle / 'diagnostics' / stage
                expected = study / 'diagnostics' / (stage.replace('/', '-') + '.txt')
                require(digest(current / 'prompt.txt') == digest(expected), f'Changed diagnostic: {bundle}/{stage}')
                require(bool((current / 'final.txt').read_text().strip()), f'Missing diagnostic answer: {bundle}/{stage}')
            require(read(bundle / 'diagnostics/status.json')['session_id'] == row['session'], f'Diagnostic session mismatch: {bundle}')
        receipt = read(result_dir / 'archive-receipt.json')
        locator = Path(receipt['path'])
        require(not locator.is_absolute() and '..' not in locator.parts, 'Archive locator must be relative to private store')
        require(digest(private / locator) == receipt['sha256'], 'Changed evaluator archive')
    print('Verified adopted bytes, 180 replay configs, 540 judgments, 360 retrospective judgments, seals and aggregate counts.' +
          (' Verified all 724 private attempt inventories and both evaluator archives.' if private else ' Private evidence not checked.'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private-store', type=Path)
    args = parser.parse_args()
    verify(Path(__file__).resolve().parent, args.private_store)
