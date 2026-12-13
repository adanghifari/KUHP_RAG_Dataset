"""Render frozen pilot pages and OCR four fixed configurations with resumable evidence."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import xml.etree.ElementTree as ET

from curation_common import ROOT, check_source, write_jsonl
from run_tesseract_pilot import OUT, digest, preflight, write_json

CACHE = ROOT / 'plan/pilot-cache'


def parse_tsv(path):
    words=[]
    with path.open(encoding='utf8', newline='') as f:
        # Tesseract TSV has literal quote tokens, not RFC CSV quoted fields.
        for row in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if row['level']=='5' and row['text'].strip():
                words.append({'t':row['text'],'x':int(row['left']),'y':int(row['top']),
                              'w':int(row['width']),'h':int(row['height']),
                              'confidence':float(row['conf']),'block':int(row['block_num']),
                              'paragraph':int(row['par_num']),'line':int(row['line_num'])})
    return words


def refresh_words(record, folder):
    if record.get('tsv_parser_version')!=2 and record['process_status']=='success':
        path=folder/'ocr.tsv'
        if digest(path)!=record['cache_file_sha256']['ocr.tsv']:
            raise ValueError('Cached TSV hash differs')
        record={**record,'words':parse_tsv(path),'tsv_parser_version':2}
        (folder/'result.json').write_text(json.dumps(record,ensure_ascii=False)+'\n',encoding='utf8')
    return record


def run(args, timeout=180):
    env = dict(os.environ, OMP_THREAD_LIMIT='1')
    started = time.perf_counter()
    p = subprocess.run([str(x) for x in args], capture_output=True, timeout=timeout,
                       encoding='utf8', errors='replace', env=env)
    if p.returncode:
        raise RuntimeError(f'Command failed ({p.returncode}): {p.stderr[:2000]}')
    return time.perf_counter() - started, p.stdout, p.stderr


def extract_bbox(executable, pdf, page, target):
    run([executable, '-f', page, '-l', page, '-bbox-layout', pdf, target])
    tree = ET.parse(target)
    pg = next(x for x in tree.iter() if x.tag.endswith('}page') or x.tag == 'page')
    words = [{'t': x.text or '', 'x': float(x.attrib['xMin']), 'y': float(x.attrib['yMin']),
              'w': float(x.attrib['xMax'])-float(x.attrib['xMin']),
              'h': float(x.attrib['yMax'])-float(x.attrib['yMin'])}
             for x in pg.iter() if x.tag.endswith('}word') or x.tag == 'word']
    return {'width': float(pg.attrib['width']), 'height': float(pg.attrib['height']), 'words': words}


def task(law, page, dpi, psm, settings):
    cfg = f'{dpi}dpi-psm{psm}'
    identity = {'law_id': law, 'pdf_page': page, 'dpi': dpi, 'psm': psm,
                'source_sha256': settings['sources'][law]['sha256'],
                'model_sha256': settings['model_sha256'],
                'binary_sha256': settings['binary_sha256'],
                'renderer_sha256': settings['renderer_sha256'],
                'language': 'ind', 'oem': 1, 'render': 'PNG full page, no preprocessing'}
    key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()[:20]
    folder = CACHE / 'ocr' / key
    folder.mkdir(parents=True, exist_ok=True)
    result_path = folder / 'result.json'
    image_dir = CACHE / 'images' / law
    image_dir.mkdir(parents=True, exist_ok=True)
    stem = image_dir / f'p{page:03}-{dpi}dpi'
    image = stem.with_suffix('.png')
    render_needed = not image.exists()
    if result_path.exists():
        old = json.loads(result_path.read_text(encoding='utf8'))
        if old['identity']==identity and old.get('image_sha256'):
            render_needed = not image.exists() or digest(image)!=old['image_sha256']
        if (old['identity'] == identity and old['process_status'] == 'success' and
                not render_needed and
                all((folder / n).exists() and digest(folder / n) == h
                    for n, h in old['cache_file_sha256'].items())):
            return refresh_words(old,folder)
    pdf = ROOT / settings['sources'][law]['local_path']
    render_seconds = 0
    out = folder / 'ocr'
    try:
        # Shared render writes are avoided by scheduling psm modes for a page together.
        if render_needed:
            render_seconds, _, _ = run([settings['pdftoppm'], '-f', page, '-l', page,
                                        '-r', dpi, '-singlefile', '-png', pdf, stem])
        seconds, _, stderr = run([settings['tesseract'], image, out,
                                 '--tessdata-dir', settings['tessdata'], '-l', 'ind',
                                 '--oem', 1, '--psm', psm,
                                 '-c', 'tessedit_create_txt=1', '-c', 'tessedit_create_tsv=1'])
        text = out.with_suffix('.txt').read_text(encoding='utf8')
        words = parse_tsv(out.with_suffix('.tsv'))
        if not text.strip() or not words:
            raise ValueError('Empty OCR text or word data')
        result = {'identity': identity, 'config_id': cfg, 'process_status': 'success',
                  'image_sha256': digest(image), 'raw_text': text, 'words': words,
                  'ocr_seconds': seconds, 'render_seconds': render_seconds, 'stderr': stderr,
                  'tsv_parser_version':2,
                  'cache_file_sha256': {p.name: digest(p) for p in [out.with_suffix('.txt'), out.with_suffix('.tsv')]}}
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        result = {'identity': identity, 'config_id': cfg, 'process_status': 'failed',
                  'error': str(error), 'image_sha256': digest(image) if image.exists() else None}
    result_path.write_text(json.dumps(result, ensure_ascii=False) + '\n', encoding='utf8')
    return result


def page_task(law, page, dpi, settings):
    return [task(law, page, dpi, psm, settings) for psm in [3, 6]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tesseract', required=True)
    parser.add_argument('--tessdata', required=True)
    parser.add_argument('--smoke-only', action='store_true')
    args = parser.parse_args()
    exe = str(Path(args.tesseract).resolve())
    data = str(Path(args.tessdata).resolve())
    pf = preflight(exe, data)
    if pf['missing']:
        write_json('preflight.json', pf)
        raise SystemExit('Dependencies unavailable')
    import shutil
    ppm = Path(shutil.which('pdftoppm'))
    bbox = ppm.parent / 'pdftotext.exe'
    if not bbox.exists():
        available = shutil.which('pdftotext')
        if not available:
            raise FileNotFoundError('pdftotext is required for PDF word coordinates')
        bbox = Path(available)
    settings = {'sources': check_source(), 'tesseract': exe, 'tessdata': data,
                'pdftoppm': str(ppm), 'pdftotext': str(bbox), 'model_sha256': pf['model_sha256'],
                'binary_sha256': digest(Path(exe)), 'renderer_sha256': digest(ppm),
                'tesseract_version': pf['version_result'],
                'model_origin': 'User-supplied ind.traineddata, float LSTM int_mode=0; upstream commit not independently verified',
                'created_at': datetime.now(timezone.utc).isoformat()}
    write_json('environment.json', settings)
    smoke = task('UU-1-2023', 170, 200, 3, settings)
    write_json('smoke.json', smoke)
    if smoke['process_status'] != 'success':
        raise SystemExit('Smoke test failed: '+smoke.get('error', 'unknown'))
    pf.update(status='passed', smoke_page=170, smoke_dpi=200, smoke_psm=3, ocr_executed=True)
    write_json('preflight.json', pf)
    print('Smoke OCR ind passed; '+str(len(smoke['words']))+' words', flush=True)
    if args.smoke_only:
        return
    selection = json.loads((OUT/'selection.json').read_text(encoding='utf8'))
    pairs = sorted({(u['law_id'], p) for u in selection['units'] for p in u['pdf_pages']})
    baseline = json.loads((OUT/'baseline.json').read_text(encoding='utf8'))
    for path, expected in baseline['input_sha256'].items():
        if digest(ROOT/path) != expected:
            raise ValueError(f'Baseline input changed: {path}')
    bbox_rows = []
    for law, page in pairs:
        file = CACHE/'bbox'/law/f'{page:03}.html'
        file.parent.mkdir(parents=True, exist_ok=True)
        bbox_rows.append({'law_id': law, 'pdf_page': page,
                          'source_sha256': settings['sources'][law]['sha256'],
                          **extract_bbox(bbox, ROOT/settings['sources'][law]['local_path'], page, file)})
    write_jsonl('audit/tesseract_ind_pilot/pdf_word_positions.jsonl', bbox_rows)
    records = []
    started = time.perf_counter()
    tasks = [(law, p, dpi) for law, p in pairs for dpi in [200, 300]]
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(page_task, law, p, dpi, settings) for law, p, dpi in tasks]
        for idx, future in enumerate(as_completed(futures), 1):
            records.extend(future.result())
            write_jsonl('audit/tesseract_ind_pilot/pages.jsonl', sorted(records,
                        key=lambda r: (r['identity']['law_id'], r['identity']['pdf_page'], r['config_id'])))
            print(f'OCR page/config pairs {idx*2}/{len(tasks)*2}', flush=True)
    run_record = {'unique_pages': len(pairs), 'configurations': 4,
                              'page_configuration_records': len(records),
                              'failures': sum(r['process_status'] != 'success' for r in records),
                              'wall_seconds_this_invocation': time.perf_counter()-started,
                              'note': 'Cached durations are original processing times, not rerun wall time; holdout OCR computed but not used for configuration selection.'}
    write_json('ocr_run_latest.json', run_record)
    if not (OUT/'ocr_run.json').exists():
        write_json('ocr_run.json', run_record)


if __name__ == '__main__':
    main()
