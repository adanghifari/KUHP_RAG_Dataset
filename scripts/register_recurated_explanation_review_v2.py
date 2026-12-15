from __future__ import annotations
import argparse
import copy
import hashlib
import json
import os
import tempfile
from collections import Counter
from pathlib import Path

EXPECTED_SOURCE = '975fc86cfa63204ee21810cb7a99918c3a16b5fd47e58dadd9562c5ff3f1dfa0'
BATCH_REL = Path('audit/recuration_v2/source_review_batches/recuration_v2_explanations_p240_256_source_review_2026-12-15_v1.json')
OVERLAY = 'audit/recuration_v2/recurated_explanations.jsonl'
EVIDENCE = 'audit/recuration_v2/source_review_evidence.jsonl'
CHANGES = 'audit/recuration_v2/recuration_changes_v2.jsonl'
SCOPE = 'audit/recuration_v2/scope_manifest_v2.json'
MANIFEST = 'audit/recuration_v2/manifest.json'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


def canonical_sha(row: dict) -> str:
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8'))


def read_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def atomic_write(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=path.name + '.', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f:
            f.write(content)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


def dump_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2) + '\n'


def dump_jsonl(rows) -> str:
    return ''.join(json.dumps(row, ensure_ascii=False, separators=(',', ':')) + '\n' for row in rows)


def main():
    ap = argparse.ArgumentParser(description='Register a visually reviewed explanation batch in the append-only v2 overlay.')
    ap.add_argument('--root', type=Path, default=Path('.'))
    args = ap.parse_args()
    root = args.root.resolve()
    out = root / 'audit' / 'recuration_v2'
    batch_path = root / BATCH_REL
    batch = read_json(batch_path)
    batch_id = batch['batch_id']
    batch_hash = file_sha(batch_path)
    entries = batch.get('entries', [])
    if not entries or len(entries) != batch.get('unit_count'):
        raise SystemExit('STOP: batch entries do not match declared count.')
    ids = [entry['unit_id'] for entry in entries]
    if len(ids) != len(set(ids)):
        raise SystemExit('STOP: duplicate unit IDs in batch.')
    if batch.get('source_law_id') != 'UU-1-2023' or batch.get('source_sha256') != EXPECTED_SOURCE:
        raise SystemExit('STOP: source identity/hash mismatch.')
    source_pdf = root / 'sources' / 'UU Nomor 1 Tahun 2023.pdf'
    if not source_pdf.is_file() or file_sha(source_pdf) != EXPECTED_SOURCE:
        raise SystemExit('STOP: local source PDF missing or hash differs from reviewed source.')

    manifest = read_json(root / MANIFEST)
    registered = manifest.get('registered_explanation_review_batches', [])
    existing_batch = next((x for x in registered if x.get('batch_id') == batch_id), None)
    if existing_batch:
        receipt_path = out / 'registered_batches' / f'{batch_id}.receipt.json'
        overlay = read_jsonl(root / OVERLAY)
        proofs = read_jsonl(root / EVIDENCE)
        rec_by = {x['unit_id']: x for x in overlay}
        proof_by = {x['unit_id']: x for x in proofs}
        if (existing_batch.get('batch_sha256') == batch_hash and set(ids).issubset(rec_by)
                and set(ids).issubset(proof_by) and receipt_path.is_file()
                and read_json(receipt_path).get('batch_sha256') == batch_hash):
            print(json.dumps({'status': 'ALREADY_REGISTERED', 'batch_id': batch_id, 'unit_count': len(ids)}, ensure_ascii=False))
            return
        raise SystemExit('STOP: batch ID already registered but artifacts do not reconcile; manual recovery required.')

    # Load every source and canonical record before any mutation.
    source_rows = read_jsonl(root / 'audit' / 'full_corpus_v1' / 'primary_pages.jsonl')
    pages = {(row['law_id'], row['pdf_page']): row for row in source_rows}
    curated = read_jsonl(root / 'data' / 'curated' / 'explanations.jsonl')
    curated_by = {row['unit_id']: row for row in curated}
    scope = read_json(root / SCOPE)
    targets = scope.get('targets', [])
    target_by = {row['unit_id']: row for row in targets}
    overlay = read_jsonl(root / OVERLAY)
    proofs = read_jsonl(root / EVIDENCE)
    changes = read_jsonl(root / CHANGES)
    overlay_by = {row['unit_id']: row for row in overlay}
    proof_by = {row['unit_id']: row for row in proofs}
    if len(target_by) != len(targets) or len(overlay_by) != len(overlay) or len(proof_by) != len(proofs):
        raise SystemExit('STOP: duplicate IDs found in current ledgers.')
    needs_review = {row['unit_id'] for row in targets if row.get('baseline_review_status') == 'needs_review'}
    if set(ids) != needs_review:
        raise SystemExit(f'STOP: batch must cover exactly the current source-review queue; expected {len(needs_review)}, got {len(ids)}.')
    if any(uid in overlay_by or uid in proof_by for uid in ids):
        raise SystemExit('STOP: at least one batch ID already has a recuration or evidence record.')

    image_by_page = {x['pdf_page']: x for x in batch.get('source_images', [])}
    for image in image_by_page.values():
        path = root / image['path']
        if not path.is_file() or file_sha(path) != image.get('sha256'):
            raise SystemExit(f"STOP: image missing/hash mismatch: {image.get('path')}")

    new_records = []
    new_proofs = []
    new_changes = []
    for entry in entries:
        uid = entry['unit_id']
        old = curated_by.get(uid)
        target = target_by.get(uid)
        if not old or not target:
            raise SystemExit(f'STOP: canonical record or scope target missing: {uid}')
        if old.get('review_status') != 'needs_review' or target.get('baseline_review_status') != 'needs_review':
            raise SystemExit(f'STOP: unexpected prior review status: {uid}')
        spans = entry.get('source_spans', [])
        if not spans:
            raise SystemExit(f'STOP: no source span for {uid}')
        chunks = []
        for span in spans:
            page = pages.get(('UU-1-2023', span['pdf_page']))
            if page is None:
                raise SystemExit(f"STOP: missing extracted source page {span['pdf_page']} for {uid}")
            lines = page['raw_text'].splitlines()
            start, end = span['line_start'], span['line_end']
            if start < 1 or end < start or end > len(lines):
                raise SystemExit(f'STOP: invalid line span for {uid}: {span}')
            chunks.append('\n'.join(lines[start-1:end]))
        excerpt = '\n'.join(chunks)
        span_pages = sorted({span['pdf_page'] for span in spans})
        visual_pages = entry.get('visual_pages', [])
        if not set(span_pages).issubset(visual_pages) or not set(visual_pages).issubset(image_by_page):
            raise SystemExit(f'STOP: visual evidence pages do not cover spans for {uid}.')

        row = copy.deepcopy(old)
        row.update({
            'pdf_pages': span_pages,
            'text': entry['verified_text'],
            'source_spans': spans,
            'review_status': 'verified_source',
        })
        heading_refs = row.get('heading_refs', {})
        locator = heading_refs.get('paragraph') or heading_refs.get('letter') or heading_refs.get('article')
        if not locator:
            raise SystemExit(f'STOP: no heading locator in canonical record: {uid}')
        image_refs = []
        for pg in visual_pages:
            image = image_by_page[pg]
            image_refs.append({
                'pdf_page': pg,
                'path': image['path'],
                'sha256': image['sha256'],
                'role': 'primary' if pg in span_pages else 'boundary_context',
            })
        text = row['text']
        proof = {
            'review_id': f'recuration-visual-v2:{uid}',
            'batch_id': batch_id,
            'batch_sha256': batch_hash,
            'unit_id': uid,
            'law_id': 'UU-1-2023',
            'source_sha256': EXPECTED_SOURCE,
            'review_status': 'verified_source',
            'reviewed_at': batch['reviewed_at'],
            'reviewer': batch['reviewer'],
            'review_method': 'visual_page_review_with_page_context',
            'verified_pdf_pages': visual_pages,
            'verified_source_spans': spans,
            'verified_source_text': text,
            'verified_source_text_sha256': sha(text.encode('utf-8')),
            'source_text_layer_excerpt': excerpt,
            'source_text_layer_excerpt_sha256': sha(excerpt.encode('utf-8')),
            'heading_label': entry['heading_label'],
            'heading_locator': locator,
            'source_images': image_refs,
            'finding': entry['finding'],
            'before_record_sha256': canonical_sha(old),
            'before_text_sha256': sha(old.get('text', '').encode('utf-8')),
            'source_review_ledger_registration': 'versioned_recuration_v2_evidence; not appended to frozen v1 ledger',
        }
        new_records.append(row)
        new_proofs.append(proof)
        new_changes.append({
            'change_id': f"recuration-v2:explanation-visual-correction:{uid.split(':', 2)[-1].replace(':', '-')}",
            'unit_id': uid,
            'operation': 'correct_ocr_text_and_source_anchor_same_id',
            'batch_id': batch_id,
            'batch_sha256': batch_hash,
            'prior_record_sha256': canonical_sha(old),
            'prior_review_status': old.get('review_status'),
            'prior_text_sha256': sha(old.get('text', '').encode('utf-8')),
            'prior_source_spans': old.get('source_spans'),
            'new_record_sha256': canonical_sha(row),
            'new_text_sha256': sha(text.encode('utf-8')),
            'new_source_spans': spans,
            'new_review_status': 'verified_source',
            'source_evidence_id': proof['review_id'],
            'source_image_paths': [x['path'] for x in image_refs],
            'reason': entry['finding'],
        })

    # Apply scope changes in memory only after every row passed preflight.
    for row in new_records:
        target = target_by[row['unit_id']]
        target.update({
            'baseline_review_status': 'verified_source',
            'input_record': OVERLAY,
            'pdf_pages': row['pdf_pages'],
            'source_spans': row['source_spans'],
        })
    all_overlay = overlay + new_records
    all_proofs = proofs + new_proofs
    all_changes = changes + new_changes
    statuses = dict(Counter(row.get('baseline_review_status') for row in targets))
    manifest['canonical_recurated_units'] = len(all_overlay)
    manifest['source_review_evidence_records'] = len(all_proofs)
    manifest['status_counts'] = statuses
    manifest['recurated_scope_sha256'] = ''  # filled after scope serialization
    batch_registration = {
        'batch_id': batch_id,
        'batch_path': BATCH_REL.as_posix(),
        'batch_sha256': batch_hash,
        'unit_ids': ids,
        'unit_count': len(ids),
        'verified_pdf_pages': sorted(image_by_page),
        'registered_at': batch['reviewed_at'],
        'append_only': True,
        'review_method': batch['review_method'],
    }
    manifest.setdefault('registered_explanation_review_batches', []).append(batch_registration)
    for image in image_by_page.values():
        manifest.setdefault('image_sha256', {})[image['path']] = image['sha256']
    known = manifest.setdefault('known_changes', [])
    known.append('19 remaining UU-1-2023 explanation units were visually transcribed from source pages p.240–256 with hashed evidence; OCR text and page-furniture spillover were corrected in the v2 overlay. Frozen v1 remains unchanged.')
    prior_gates = manifest.get('remaining_acceptance_gates', [])
    gates = []
    for gate in prior_gates:
        if 'needs_review status' in gate or 'still have needs_review' in gate:
            continue
        if gate not in gates:
            gates.append(gate)
    if statuses.get('needs_review', 0):
        gates.insert(0, f"{statuses['needs_review']} in-scope targets still have needs_review status and require source verification.")
    else:
        gates.insert(0, 'All v2 in-scope source-text review statuses are verified_source; this is not a legal-currentness or independent legal-opinion review.')
    gates.extend([
        'Resolve or explicitly qualify remaining candidate explanation mappings and review out-of-scope mapping records before active RAG publication.',
        'Audit the 2026 amendment effects against the 2023 KUHP text and determine the current consolidated legal text at the chosen snapshot date.',
        'Build an importable RAG package with stable IDs, complete citation metadata, and explicit amendment/supersession handling.',
        'Run retrieval and citation acceptance evaluation; scope/evidence integrity validation alone does not establish answer quality.',
        'No active RAG index is created by this source-review registration.',
    ])
    manifest['remaining_acceptance_gates'] = list(dict.fromkeys(gates))

    scope_text = dump_json(scope)
    manifest['recurated_scope_sha256'] = sha(scope_text.encode('utf-8'))
    receipt = {
        'batch_id': batch_id,
        'batch_path': BATCH_REL.as_posix(),
        'batch_sha256': batch_hash,
        'unit_ids': ids,
        'unit_count': len(ids),
        'source_sha256': EXPECTED_SOURCE,
        'status': 'registered_append_only',
        'registered_at': batch['reviewed_at'],
    }
    # Write only the versioned v2 overlay and registration metadata. v1 and canonical source ledgers are untouched.
    atomic_write(root / OVERLAY, dump_jsonl(all_overlay))
    atomic_write(root / EVIDENCE, dump_jsonl(all_proofs))
    atomic_write(root / CHANGES, dump_jsonl(all_changes))
    atomic_write(root / SCOPE, scope_text)
    atomic_write(root / MANIFEST, dump_json(manifest))
    atomic_write(out / 'registered_batches' / f'{batch_id}.receipt.json', dump_json(receipt))
    print(json.dumps({
        'status': 'REGISTERED_APPEND_ONLY',
        'batch_id': batch_id,
        'units_registered': len(ids),
        'scope_status_counts': statuses,
        'overlay_records': len(all_overlay),
        'evidence_records': len(all_proofs),
        'v1_ledgers_modified': False,
        'active_rag_approval': False,
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
