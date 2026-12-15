import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const ROOT = path.resolve(process.argv[2] || '.');
const OUT = path.join(ROOT, 'data', 'rag', 'v2');
const AUDIT = path.join(ROOT, 'audit', 'recuration_v2', 'rag_snapshot_v2');
const SNAPSHOT_DATE = '2026-12-15';
const EXPECTED = {
  'UU-1-2023': '975fc86cfa63204ee21810cb7a99918c3a16b5fd47e58dadd9562c5ff3f1dfa0',
  'UU-1-2026': '30093fb70627df6a22327bb58a959502634d4efc110cd931291dd135b6eef389',
};
const BPK23 = 'https://peraturan.bpk.go.id/Details/234935/uu-no-1-tahun-2023';
const BPK26 = 'https://peraturan.bpk.go.id/Details/337869/uu-no-1-tahun-2026';
const MK275 = 'https://www.mkri.id/berita/delik-penghinaan-presiden-hanya-dapat-dituntut-berdasarkan-aduan-presiden-wapres-25579';
const MK27 = 'https://www.mkri.id/berita/ancaman-pidana-penggunaan-lambang-negara-untuk-keperluan-tertentu-tanpa-hak-inkonstitusional-25581';
const MK282 = 'https://www.mkri.id/perkara/persidangan/putusan?search=282%2FPUU-XXIII%2F2025';
const MK282_PDF = 'https://s.mkri.id/public/content/persidangan/putusan/putusan_mkri_14867_1787904875.pdf';
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const shaText = (s) => sha(Buffer.from(s, 'utf8'));
const readJson = (f) => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
const readJsonl = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8').split(/\r?\n/).filter(Boolean).map(JSON.parse);
const fileSha = (f) => sha(fs.readFileSync(path.join(ROOT, f)));
const writeJson = (f, x) => fs.writeFileSync(f, JSON.stringify(x, null, 2) + '\n', 'utf8');
const writeJsonl = (f, xs) => fs.writeFileSync(f, xs.map((x) => JSON.stringify(x)).join('\n') + '\n', 'utf8');
const assert = (ok, m) => { if (!ok) throw new Error(m); };
const mapBy = (xs, field = 'unit_id') => new Map(xs.map((x) => [x[field], x]));
const clean = (s) => String(s ?? '').replace(/\r\n?/g, '\n').split('\n').map((x) => x.replace(/[\t ]+/g, ' ').trim()).join('\n').replace(/\n{3,}/g, '\n\n').trim();
const applyVisualCorrections = (sourceText, row) => {
  let result = clean(sourceText);
  for (const correction of row.corrections || []) {
    const matches = result.split(correction.before).length - 1;
    assert(matches === 1, row.unit_id + ': expected one match for ' + correction.correction_id + ', got ' + matches);
    result = result.replace(correction.before, correction.after);
  }
  assert(result === row.verified_text && shaText(result) === row.verified_text_sha256, row.unit_id + ': visual correction text/hash mismatch');
  return result;
};
const pagesOf = (xs) => [...new Set((xs || []).map(Number).filter(Number.isInteger))].sort((a, b) => a - b);
const spansOf = (xs) => (xs || []).map((x) => ({ pdf_page: Number(x.pdf_page), line_start: Number(x.line_start), line_end: Number(x.line_end) }));
const verifySpans = (law, spans, pageBy) => {
  assert(Array.isArray(spans) && spans.length, law + ': no source spans');
  for (const s of spans) {
    const p = pageBy.get(law + ':' + s.pdf_page);
    assert(p, law + ': missing source PDF page ' + s.pdf_page);
    const n = String(p.raw_text || '').split(/\r?\n/).length;
    assert(s.line_start >= 1 && s.line_end >= s.line_start && s.line_end <= n, law + ': invalid line span p' + s.pdf_page);
  }
};
function amendedArticle(verified, target) {
  const escaped = String(target).split('').map((c) => '.?+*^$()|[]{}\\'.includes(c) ? '\\' + c : c).join('');
  const re = new RegExp('(?:^|\\n)(Pasal[ \\t]+' + escaped + '[ \\t]*\\n[\\s\\S]*)');
  const m = String(verified || '').match(re);
  assert(m, 'verified amendment text has no standalone Pasal ' + target + ' heading');
  const full = clean(m[1]);
  const heading = new RegExp('^Pasal[ \\t]+' + escaped + '\\n');
  assert(heading.test(full), 'bad extracted heading for Pasal ' + target);
  return full.replace(heading, '');
}
function splitText(text, maxChars = 2200) {
  const ranges = [];
  let start = 0;
  while (start < text.length) {
    const limit = Math.min(start + maxChars, text.length);
    if (limit === text.length) { ranges.push({ start, end: limit }); break; }
    let end = -1;
    const chooseLast = (re) => {
      re.lastIndex = start;
      let last = null, m;
      while ((m = re.exec(text)) && re.lastIndex <= limit) last = { start: m.index, end: re.lastIndex };
      return last;
    };
    const minBoundary = start + Math.floor(maxChars * 0.55);
    let b = chooseLast(/\n[ \t]*\n/g);
    if (b && b.end >= minBoundary) end = b.end;
    if (end < 0) { b = chooseLast(/[.!?][ \t\n]+/g); if (b && b.end >= minBoundary) end = b.end; }
    if (end < 0) {
      let i = text.lastIndexOf(' ', limit);
      const nl = text.lastIndexOf('\n', limit);
      i = Math.max(i, nl);
      if (i >= minBoundary) end = i + 1;
    }
    if (end < 0) {
      const nextSpace = text.slice(limit).search(/[ \t\n]/);
      end = nextSpace < 0 ? text.length : limit + nextSpace + 1;
    }
    if (end <= start) end = limit;
    ranges.push({ start, end });
    start = end;
  }
  let cursor = 0;
  for (const r of ranges) {
    if (r.start !== cursor || r.end <= r.start) throw new Error('text chunk ranges overlap or omit source text');
    cursor = r.end;
  }
  if (cursor !== text.length) throw new Error('text chunk ranges do not cover source text');
  return ranges.map((r) => ({ ...r, source_excerpt: text.slice(r.start, r.end) }));
}
function splitArticle(a) {
  const t = a.text;
  const ayatRe = /^[\t ]*\((\d+)\)[\t ]*/gm;
  const ayats = [...t.matchAll(ayatRe)];
  let groups = [];
  if (!ayats.length) groups = [{ start: 0, end: t.length, paragraph: null, kind: 'article' }];
  else {
    if (ayats[0].index > 0) groups.push({ start: 0, end: ayats[0].index, paragraph: null, kind: 'article_context' });
    for (let i = 0; i < ayats.length; i++) groups.push({
      start: ayats[i].index, end: i + 1 < ayats.length ? ayats[i + 1].index : t.length,
      paragraph: Number(ayats[i][1]), kind: 'ayat',
    });
  }
  const out = [];
  for (const g of groups) {
    const body = t.slice(g.start, g.end);
    const letterRe = /^[\t ]*([a-z]{1,2})\.[\t ]+/gm;
    const letters = [...body.matchAll(letterRe)];
    if (body.length > 3500 && letters.length > 1) {
      const first = letters[0].index;
      if (first > 0) out.push({ start: g.start, end: g.start + first, paragraph: g.paragraph, kind: 'ayat_context' });
      for (let i = 0; i < letters.length; i++) out.push({
        start: g.start + letters[i].index,
        end: g.start + (i + 1 < letters.length ? letters[i + 1].index : body.length),
        paragraph: g.paragraph, letter: letters[i][1], kind: 'huruf',
      });
    } else out.push(g);
  }
  const sorted = out.slice().sort((x, y) => x.start - y.start);
  let cursor = 0;
  for (const x of sorted) {
    assert(x.start === cursor && x.end > x.start, 'article ' + a.article + ': chunk ranges overlap or omit source text');
    cursor = x.end;
  }
  assert(cursor === t.length, 'article ' + a.article + ': chunks do not cover entire text');
  return out.map((x) => ({ ...x, source_excerpt: t.slice(x.start, x.end) }));
}

try {
  fs.mkdirSync(OUT, { recursive: true });
  fs.mkdirSync(AUDIT, { recursive: true });
  const sourceManifest = readJson('source_manifest.json');
  const v2 = readJson('audit/recuration_v2/manifest.json');
  const scope = readJson('audit/recuration_v2/scope_manifest_v2.json');
  const prior = readJson('audit/recuration_v2/validation.json');
  assert(prior.status === 'PASS', 'recuration v2 validator is not PASS');
  assert(v2.status === 'prepared_not_active' && scope.targets.length === 1759, 'unexpected v2 scope state');
  assert(scope.targets.every((x) => x.baseline_review_status === 'verified_source'), 'non-verified target in v2 scope');
  const sourceById = new Map(sourceManifest.sources.map((x) => [x.id, x]));
  for (const id of Object.keys(EXPECTED)) {
    assert(sourceById.get(id)?.sha256 === EXPECTED[id] && fileSha(sourceById.get(id).local_path) === EXPECTED[id], id + ' frozen PDF hash mismatch');
  }
  const pageBy = new Map(readJsonl('audit/full_corpus_v1/primary_pages.jsonl').map((x) => [x.law_id + ':' + x.pdf_page, x]));
  const normBase = readJsonl('data/curated/normative_units.jsonl').filter((x) => x.unit_type === 'pasal');
  const normOver = readJsonl('audit/recuration_v2/recurated_normative_units_v2.jsonl');
  const normProof = readJsonl('audit/recuration_v2/normative_review_evidence_v2.jsonl');
  const amendments = readJsonl('data/curated/amendments_2026.jsonl');
  const amendOver = readJsonl('audit/recuration_v2/recurated_amendments_2026.jsonl');
  const amendProof = readJsonl('audit/recuration_v2/amendment_text_review_evidence_v2.jsonl');
  const baseEx = readJsonl('data/curated/explanations.jsonl');
  const overEx = readJsonl('audit/recuration_v2/recurated_explanations.jsonl');
  const proofEx = readJsonl('audit/recuration_v2/source_review_evidence.jsonl');
  const sourceReviews = readJsonl('audit/full_corpus_v1/source_reviews.jsonl');
  const retractions = readJsonl('audit/full_corpus_v1/source_review_retractions.jsonl');
  const legacyReviews = readJsonl('audit/reviews.jsonl');
  const normBaseBy = mapBy(normBase), normOverBy = mapBy(normOver), normProofBy = mapBy(normProof);
  const amendOverBy = mapBy(amendOver, 'item_id'), amendProofBy = mapBy(amendProof);
  const baseExBy = mapBy(baseEx), overExBy = mapBy(overEx), proofExBy = mapBy(proofEx), reviewBy = mapBy(sourceReviews);
  const sourceReviewBy = reviewBy;
  const retracted = new Set(retractions.map((x) => x.source_review_id));
  const legacyByUnit = new Map();
  for (const x of legacyReviews) { if (!legacyByUnit.has(x.unit_id)) legacyByUnit.set(x.unit_id, []); legacyByUnit.get(x.unit_id).push(x); }
  const manualImage = 'audit/recuration_v2/evidence_images/UU-1-2023-p345-180dpi.png';
  const manualImageHash = '8447f182dcb2052eadb8a5c658106c60de330ce5dddc3884bbe3805dec3889f4';
  assert(fileSha(manualImage) === manualImageHash, 'p.345 manual visual image hash mismatch');
  const manualCorrections = readJsonl('audit/recuration_v2/rag_snapshot_v2/manual_visual_corrections.jsonl');
  assert(manualCorrections.length === 1, 'expected one append-only manual visual correction record');
  const correctionByUnit = mapBy(manualCorrections);
  for (const row of manualCorrections) {
    assert(row.review_status === 'verified_source' && row.law_id === 'UU-1-2023' && row.source_sha256 === EXPECTED['UU-1-2023'], row.unit_id + ': correction source/status mismatch');
    assert(row.review_scope === 'complete_unit_text_and_boundary' && row.reviewer && row.reviewed_at, row.unit_id + ': incomplete review metadata');
    assert(row.source_images?.length === row.pdf_pages?.length, row.unit_id + ': missing page image evidence');
    for (const image of row.source_images) assert(fileSha(image.path) === image.sha256, row.unit_id + ': source image hash mismatch ' + image.path);
    const source = normBaseBy.get(row.unit_id);
    assert(source, row.unit_id + ': source unit missing');
    verifySpans('UU-1-2023', spansOf(row.source_spans), pageBy);
    assert(JSON.stringify(pagesOf(row.source_spans.map((x) => x.pdf_page))) === JSON.stringify(pagesOf(row.pdf_pages)), row.unit_id + ': source span/page mismatch');
    applyVisualCorrections(source.text, row);
  }
  const manualChecks = [622, 623, 624].map((n, i) => ({
    review_id: 'rag-v2-visual-check:uu2023-p345:pasal-' + n,
    unit_id: 'UU-1-2023:penjelasan:pasal-' + n, law_id: 'UU-1-2023',
    source_sha256: EXPECTED['UU-1-2023'], review_status: 'verified_source',
    review_scope: 'complete_unit_text_and_boundary', reviewed_at: SNAPSHOT_DATE, reviewer: 'Codex (visual review)',
    pdf_pages: [345], source_spans: [{ pdf_page: 345, line_start: [5, 7, 9][i], line_end: [5, 7, 9][i] }],
    verified_text: 'Cukup jelas.', source_image: { path: manualImage, sha256: manualImageHash, render_dpi: 180 },
    finding: 'Rendered PDF p.345 shows the Pasal ' + n + ' heading followed by “Cukup jelas.” before the next heading.',
  }));
  manualChecks.push(...manualCorrections.map((row) => ({ ...row, source_image: row.source_images[0] })));
  writeJsonl(path.join(AUDIT, 'manual_visual_checks.jsonl'), manualChecks);
  const manualBy = mapBy(manualChecks);
  const explanationChanges = readJsonl('data/curated/explanation_changes_2026.jsonl');

  const articleTargets = scope.targets.filter((x) => x.unit_kind === 'article');
  assert(articleTargets.length === 624, 'expected 624 verified article targets');
  const amendmentRows = amendments.filter((x) => !String(x.operation_verified).startsWith('penjelasan_'));
  const deletions = new Map(amendmentRows.filter((x) => x.operation_verified === 'pasal_dihapus').map((x) => [String(x.target_article), x]));
  assert(deletions.size === 2 && deletions.has('615') && deletions.has('616'), 'expected repeal of Pasal 615 and 616');
  const replacementByArticle = new Map(), insertion = [];
  for (const item of amendmentRows) {
    if (item.operation_verified === 'pasal_dihapus') continue;
    const rec = amendOverBy.get(item.item_id), proof = amendProofBy.get(item.item_id);
    assert(rec && proof && rec.text_2026_review_status === 'verified_source' && proof.text_review_status === 'verified_source', 'amendment item ' + item.item_number + ' lacks verified text');
    assert(rec.text_2026_candidate === rec.text_2026_verified && proof.verified_text === rec.text_2026_verified, 'amendment item ' + item.item_number + ' text/proof mismatch');
    assert(rec.mapping_review_status === 'verified_source' && rec.source_2026_sha256 === EXPECTED['UU-1-2026'], 'amendment item ' + item.item_number + ' mapping/source mismatch');
    verifySpans('UU-1-2026', spansOf(rec.text_2026_source_spans_verified), pageBy);
    const number = String(item.target_article);
    if (item.operation_verified === 'pasal_disisipkan') insertion.push({ item, rec });
    assert(!replacementByArticle.has(number), 'duplicate amendment target Pasal ' + number);
    replacementByArticle.set(number, { item, rec, proof, text: amendedArticle(rec.text_2026_verified, number) });
  }
  assert(insertion.length === 1 && String(insertion[0].item.target_article) === '599A', 'expected inserted Pasal 599A');
  assert(replacementByArticle.size === 49, 'expected 48 article changes and one insertion');

  const articleRecords = [];
  for (const t of articleTargets) {
    const number = String(t.context?.article ?? t.unit_id.match(/pasal-(.+)$/)?.[1] ?? '');
    if (deletions.has(number)) continue;
    const r = normOverBy.get(t.unit_id) || normBaseBy.get(t.unit_id);
    assert(r && r.review_status === 'verified_source' && t.baseline_review_status === 'verified_source', t.unit_id + ' has no source-verified article text');
    const baseText = r.text;
    verifySpans('UU-1-2023', spansOf(r.source_spans), pageBy);
    let evidenceRef;
    if (normOverBy.has(t.unit_id)) {
      const p = normProofBy.get(t.unit_id);
      assert(p && p.review_status === 'verified_source' && p.verified_text === baseText && p.verified_text_sha256 === shaText(baseText), t.unit_id + ' v2 proof mismatch');
      evidenceRef = 'audit/recuration_v2/normative_review_evidence_v2.jsonl#' + p.review_id;
    } else {
      const p = reviewBy.get(t.unit_id);
      if (p && p.review_status === 'verified_source' && !retracted.has(p.review_id)) {
        if (p.verified_text != null) assert(p.verified_text === baseText, t.unit_id + ' differs from active review text');
        evidenceRef = 'audit/full_corpus_v1/source_reviews.jsonl#' + p.review_id;
      } else {
        const old = (legacyByUnit.get(t.unit_id) || []).find((x) => x.review_type === 'article' && x.review_status === 'verified_source' && x.source_sha256 === EXPECTED['UU-1-2023']);
        assert(old, t.unit_id + ' lacks a source-review record');
        evidenceRef = 'audit/reviews.jsonl#' + old.review_id;
      }
    }
    const amendment = replacementByArticle.get(number);
    let text = clean(baseText), sourceLaw = 'UU-1-2023', sourceHash = EXPECTED['UU-1-2023'], sourceUrl = BPK23;
    let sourcePages = pagesOf(r.pdf_pages || r.source_spans.map((x) => x.pdf_page));
    let amendmentItem = null, sourceUnit = t.unit_id, priorEvidenceRef = null, manualVisualCorrectionId = null;
    if (amendment) {
      text = amendment.text; sourceLaw = 'UU-1-2026'; sourceHash = EXPECTED['UU-1-2026']; sourceUrl = BPK26;
      sourcePages = pagesOf(amendment.rec.text_2026_pdf_pages_verified);
      amendmentItem = { item_number: amendment.item.item_number, item_id: amendment.item.item_id, operation: amendment.item.operation_verified };
      sourceUnit = amendment.item.item_id;
      evidenceRef = 'audit/recuration_v2/amendment_text_review_evidence_v2.jsonl#' + amendment.proof.review_id;
    }
    const visualCorrection = correctionByUnit.get(t.unit_id);
    if (visualCorrection) {
      assert(!amendment && number === '477', t.unit_id + ': unexpected correction target or current amendment');
      priorEvidenceRef = evidenceRef;
      text = applyVisualCorrections(baseText, visualCorrection);
      manualVisualCorrectionId = visualCorrection.review_id;
      evidenceRef = 'audit/recuration_v2/rag_snapshot_v2/manual_visual_checks.jsonl#' + visualCorrection.review_id;
    }
    articleRecords.push({
      document_id: 'KUHP:current:pasal-' + number, record_type: 'statute_article', law_id: 'UU-1-2023', article: number,
      legal_status: 'in_force_as_of_snapshot', review_status: 'verified_source',
      text, text_sha256: shaText(text), source_law_id: sourceLaw, source_sha256: sourceHash,
      source_official_url: sourceUrl, source_pdf_pages: sourcePages, source_unit_id: sourceUnit,
      source_evidence_ref: evidenceRef, prior_source_evidence_ref: priorEvidenceRef,
      manual_visual_correction_id: manualVisualCorrectionId, amendment_item: amendmentItem,
      citation_label: 'UU No. 1 Tahun 2023 tentang KUHP, Pasal ' + number,
      citation_urls: amendment ? [BPK23, BPK26] : [BPK23],
    });
  }
  for (const x of insertion) {
    const item = x.item, rec = x.rec, proof = amendProofBy.get(item.item_id), number = String(item.target_article);
    const text = amendedArticle(rec.text_2026_verified, number);
    articleRecords.push({
      document_id: 'KUHP:current:pasal-' + number, record_type: 'statute_article', law_id: 'UU-1-2023', article: number,
      legal_status: 'in_force_as_of_snapshot', review_status: 'verified_source', text, text_sha256: shaText(text),
      source_law_id: 'UU-1-2026', source_sha256: EXPECTED['UU-1-2026'], source_official_url: BPK26,
      source_pdf_pages: pagesOf(rec.text_2026_pdf_pages_verified), source_unit_id: item.item_id,
      source_evidence_ref: 'audit/recuration_v2/amendment_text_review_evidence_v2.jsonl#' + proof.review_id,
      amendment_item: { item_number: item.item_number, item_id: item.item_id, operation: item.operation_verified },
      citation_label: 'UU No. 1 Tahun 2023 tentang KUHP, Pasal ' + number + ' (disisipkan melalui UU No. 1 Tahun 2026, Pasal VII angka ' + item.item_number + ')',
      citation_urls: [BPK23, BPK26],
    });
  }
  articleRecords.sort((a, b) => {
    const x = String(a.article).match(/^(\d+)(.*)$/), y = String(b.article).match(/^(\d+)(.*)$/);
    return Number(x?.[1] || 0) - Number(y?.[1] || 0) || String(x?.[2] || '').localeCompare(String(y?.[2] || ''));
  });
  const articleIds = new Set(articleRecords.map((x) => x.article));
  assert(articleRecords.length === 623 && articleIds.size === 623 && articleIds.has('599A') && !articleIds.has('615') && !articleIds.has('616'), 'wrong current article set');

  const scopeEx = scope.targets.filter((x) => x.unit_kind === 'explanation' && x.law_id === 'UU-1-2023');
  assert(scopeEx.length === 937 && explanationChanges.length === 4, 'expected 937 current explanation targets and four replacements');
  const replacedIds = new Set(explanationChanges.map((x) => x.source_2023_explanation_unit_id));
  const currentEx = [], usedManual = new Set();
  for (const t of scopeEx) {
    if (replacedIds.has(t.unit_id)) continue;
    const r = overExBy.get(t.unit_id) || baseExBy.get(t.unit_id);
    assert(r && t.baseline_review_status === 'verified_source' && String(r.text || '').trim(), t.unit_id + ' missing verified explanation');
    verifySpans('UU-1-2023', spansOf(r.source_spans), pageBy);
    let proofRef;
    if (overExBy.has(t.unit_id)) {
      const p = proofExBy.get(t.unit_id);
      assert(p && p.review_status === 'verified_source' && p.verified_source_text === r.text && p.verified_source_text_sha256 === shaText(r.text), t.unit_id + ' v2 explanation proof mismatch');
      proofRef = 'audit/recuration_v2/source_review_evidence.jsonl#' + p.review_id;
    } else {
      const p = sourceReviewBy.get(t.unit_id);
      if (p && p.review_status === 'verified_source' && !retracted.has(p.review_id)) {
        assert(p.verified_text === r.text, t.unit_id + ' differs from active visual transcription');
        proofRef = 'audit/full_corpus_v1/source_reviews.jsonl#' + p.review_id;
      } else {
        const q = manualBy.get(t.unit_id);
        assert(q && q.verified_text === r.text, t.unit_id + ' has no active source proof');
        usedManual.add(t.unit_id);
        proofRef = 'audit/recuration_v2/rag_snapshot_v2/manual_visual_checks.jsonl#' + q.review_id;
      }
    }
    const c = r.context || t.context || {};
    const article = c.article == null ? null : String(c.article);
    const paragraph = c.paragraph == null ? null : Number(c.paragraph);
    const label = article ? 'UU No. 1 Tahun 2023 tentang KUHP, Penjelasan Pasal ' + article + (paragraph == null ? '' : ' Ayat (' + paragraph + ')') : 'UU No. 1 Tahun 2023 tentang KUHP, Penjelasan Umum';
    currentEx.push({
      document_id: 'KUHP:current:explanation:' + t.unit_id, record_type: 'statute_explanation', law_id: 'UU-1-2023',
      legal_status: 'in_force_as_of_snapshot', review_status: 'verified_source', source_unit_id: t.unit_id,
      context: { article, paragraph, letter: c.letter ?? null }, context_mapping_status: t.mapping_status,
      text: clean(r.text), text_sha256: shaText(clean(r.text)), source_text_sha256: shaText(r.text), source_law_id: 'UU-1-2023', source_sha256: EXPECTED['UU-1-2023'],
      source_official_url: BPK23, source_pdf_pages: pagesOf(r.pdf_pages || r.source_spans.map((x) => x.pdf_page)),
      source_evidence_ref: proofRef, citation_label: label, citation_urls: [BPK23],
    });
  }
  for (const change of explanationChanges) {
    assert(change.text_review_status === 'verified_source' && change.source_2026_sha256 === EXPECTED['UU-1-2026'], change.replacement_id + ' not verified');
    const p = sourceReviewBy.get(change.source_2026_explanation_unit_id);
    assert(p && p.review_status === 'verified_source' && !retracted.has(p.review_id) && p.verified_text === change.text_2026_verified, change.replacement_id + ' lacks matching active 2026 review');
    verifySpans('UU-1-2026', spansOf(p.verified_source_spans), pageBy);
    const article = String(change.target_article), paragraph = change.target_paragraph == null ? null : Number(change.target_paragraph);
    const label = 'UU No. 1 Tahun 2023 tentang KUHP, Penjelasan Pasal ' + article + (paragraph == null ? '' : ' Ayat (' + paragraph + ')');
    currentEx.push({
      document_id: 'KUHP:current:explanation:' + change.replacement_id, record_type: 'statute_explanation', law_id: 'UU-1-2023',
      legal_status: 'in_force_as_of_snapshot', review_status: 'verified_source', source_unit_id: change.source_2026_explanation_unit_id,
      replacement_id: change.replacement_id, context: { article, paragraph, letter: null },
      context_mapping_status: 'amendment_replacement_verified', text: clean(change.text_2026_verified),
      text_sha256: shaText(clean(change.text_2026_verified)), source_text_sha256: shaText(change.text_2026_verified), source_law_id: 'UU-1-2026', source_sha256: EXPECTED['UU-1-2026'],
      source_official_url: BPK26, source_pdf_pages: pagesOf(p.pdf_pages || p.verified_source_spans.map((x) => x.pdf_page)),
      source_evidence_ref: 'audit/full_corpus_v1/source_reviews.jsonl#' + p.review_id,
      amendment_item: { item_number: change.item_number, item_id: 'UU-1-2026:pasal-vii:item-' + change.item_number, operation: 'penjelasan_diubah' },
      citation_label: label, citation_urls: [BPK23, BPK26],
    });
  }
  assert(usedManual.size === 3 && currentEx.length === 937, 'current explanation count/proof reconciliation failed');
  currentEx.sort((a, b) => Number(a.context.article || 0) - Number(b.context.article || 0) || Number(a.context.paragraph || 0) - Number(b.context.paragraph || 0));

  // Whole provisions struck down by MK 282 are retained as source records with an explicit non-operative status.
  for (const article of articleRecords) {
    if (['240', '241'].includes(article.article)) article.legal_status = 'not_in_force_as_of_snapshot';
  }
  for (const explanation of currentEx) {
    if (explanation.context?.article === '240') explanation.legal_status = 'not_in_force_as_of_snapshot';
  }

  const mk = [
    {
      effect_id: 'legal-effect:mk-275-puu-xxiii-2025:pasal-220-ayat-1', record_type: 'constitutional_court_effect',
      decision_number: '275/PUU-XXIII/2025', decision_date: '2026-08-12', article_ref: 'UU-1-2023:pasal-220:ayat-1',
      legal_effect: 'conditionally_unconstitutional_with_binding_interpretation',
      text: 'Putusan MK Nomor 275/PUU-XXIII/2025 menyatakan Pasal 220 ayat (1) tidak mempunyai kekuatan hukum mengikat secara bersyarat sepanjang tidak dimaknai bahwa tindak pidana dalam Pasal 218 dan Pasal 219 hanya dapat dituntut berdasarkan aduan oleh Presiden dan/atau Wakil Presiden.',
      official_sources: [{ title: 'JDIH BPK, UU No. 1 Tahun 2023 (Uji Materi)', url: BPK23 }, { title: 'MK, Putusan 275/PUU-XXIII/2025', url: 'https://www.mkri.id/perkara/persidangan/putusan?search=275%2FPUU-XXIII%2F2025' }, { title: 'MK, ringkasan amar Putusan 275', url: MK275 }],
    },
    {
      effect_id: 'legal-effect:mk-27-puu-xxiv-2026:pasal-237-huruf-c', record_type: 'constitutional_court_effect',
      decision_number: '27/PUU-XXIV/2026', decision_date: '2026-08-12', article_ref: 'UU-1-2023:pasal-237:huruf-c',
      legal_effect: 'unconstitutional_no_binding_force',
      text: 'Putusan MK Nomor 27/PUU-XXIV/2026 menyatakan Pasal 237 huruf c UU No. 1 Tahun 2023 bertentangan dengan UUD NRI Tahun 1945 dan tidak mempunyai kekuatan hukum mengikat. Efek ini hanya mencakup huruf c, bukan huruf lain pada Pasal 237.',
      official_sources: [{ title: 'JDIH BPK, UU No. 1 Tahun 2023 (Uji Materi)', url: BPK23 }, { title: 'MK, Putusan 27/PUU-XXIV/2026', url: MK27 }],
    },
    {
      effect_id: 'legal-effect:mk-282-puu-xxiii-2025:pasal-240-241', record_type: 'constitutional_court_effect',
      decision_number: '282/PUU-XXIII/2025', decision_date: '2026-08-28', article_ref: 'UU-1-2023:pasal-240',
      affected_provisions: ['UU-1-2023:pasal-240', 'UU-1-2023:penjelasan:pasal-240', 'UU-1-2023:pasal-241'],
      legal_effect: 'unconstitutional_no_binding_force',
      text: 'Putusan MK Nomor 282/PUU-XXIII/2025 menyatakan Pasal 240 dan Penjelasan Pasal 240 serta Pasal 241 UU No. 1 Tahun 2023 bertentangan dengan UUD NRI Tahun 1945 dan tidak mempunyai kekuatan hukum mengikat. Teks sumber dipertahankan untuk konteks historis dan ditandai tidak berlaku pada snapshot ini.',
      official_sources: [{ title: 'MK, Putusan 282/PUU-XXIII/2025 (halaman perkara)', url: MK282 }, { title: 'MK, salinan resmi Putusan 282/PUU-XXIII/2025', url: MK282_PDF }, { title: 'JDIH BPK, UU No. 1 Tahun 2023', url: BPK23 }],
    },
  ].map((x) => ({ ...x, review_status: 'verified_source', legal_status: 'operative_as_of_snapshot', snapshot_date: SNAPSHOT_DATE, text_sha256: shaText(x.text), citation_label: 'Putusan MK No. ' + x.decision_number + ' (' + x.decision_date + ')', retrieval_eligible: true }));
  const effects = mk.slice();
  for (const n of ['615', '616']) {
    const item = deletions.get(n), rec = amendOverBy.get(item.item_id), proof = amendProofBy.get(item.item_id);
    assert(rec?.text_2026_review_status === 'verified_source' && proof?.text_review_status === 'verified_source', 'repeal text not verified for Pasal ' + n);
    const text = 'Pasal ' + n + ' UU No. 1 Tahun 2023 dihapus oleh UU No. 1 Tahun 2026, Pasal VII angka ' + item.item_number + '. Teks lama Pasal ' + n + ' tidak disajikan sebagai norma yang berlaku.';
    effects.push({
      effect_id: 'legal-effect:repeal:pasal-' + n, record_type: 'repeal_notice', article_ref: 'UU-1-2023:pasal-' + n,
      legal_effect: 'repealed', legal_status: 'not_in_force_as_of_snapshot', review_status: 'verified_source',
      snapshot_date: SNAPSHOT_DATE, text, text_sha256: shaText(text), amendment_item: { item_number: item.item_number, item_id: item.item_id },
      source_law_id: 'UU-1-2026', source_sha256: EXPECTED['UU-1-2026'], source_official_url: BPK26,
      source_pdf_pages: pagesOf(rec.text_2026_pdf_pages_verified),
      source_evidence_ref: 'audit/recuration_v2/amendment_text_review_evidence_v2.jsonl#' + proof.review_id,
      official_sources: [{ title: 'JDIH BPK, UU No. 1 Tahun 2026', url: BPK26 }],
      citation_label: 'UU No. 1 Tahun 2026, Pasal VII angka ' + item.item_number, retrieval_eligible: true,
    });
  }
  const courtEffectsByArticle = new Map([['220', [mk[0]]], ['237', [mk[1]]], ['240', [mk[2]]], ['241', [mk[2]]]]);

  const chunks = [];
  for (const article of articleRecords) {
    const segments = splitArticle(article);
    let part = 0;
    for (const seg of segments) {
      part++;
      let label = article.citation_label;
      if (seg.paragraph != null) label += ', Ayat (' + seg.paragraph + ')';
      if (seg.letter) label += ', huruf ' + seg.letter;
      let text = article.citation_label + '\n' + seg.source_excerpt;
      const relatedEffects = (courtEffectsByArticle.get(article.article) || []).filter((effect) =>
        article.article !== '220' || seg.paragraph == null || seg.paragraph === 1);
      if (relatedEffects.length) text += '\n\nStatus hukum berdasarkan Putusan MK:\n' + relatedEffects.map((effect) => effect.text).join('\n');
      const suffix = (seg.paragraph == null ? 'body' : 'ayat-' + seg.paragraph) + (seg.letter ? '-huruf-' + seg.letter : '');
      chunks.push({
        chunk_id: 'rag-v2:article:' + article.article + ':' + suffix + ':part-' + part,
        document_id: article.document_id, record_type: 'statute_article', retrieval_eligible: true,
        law_id: article.law_id, article: article.article,
        locator: { type: seg.kind, paragraph: seg.paragraph ?? null, letter: seg.letter ?? null },
        text, source_excerpt: seg.source_excerpt, source_char_start: seg.start, source_char_end: seg.end,
        source_text_sha256: article.text_sha256,
        citation: { label, official_urls: article.citation_urls, pdf_pages: article.source_pdf_pages, source_law_id: article.source_law_id, source_sha256: article.source_sha256 },
        source_evidence_ref: article.source_evidence_ref, manual_visual_correction_id: article.manual_visual_correction_id,
        review_status: 'verified_source', legal_status: article.legal_status,
        amendment_item: article.amendment_item || null,
        related_legal_effect_ids: relatedEffects.map((effect) => effect.effect_id),
      });
    }
  }
  for (const exp of currentEx) {
    const key = exp.document_id.slice('KUHP:current:explanation:'.length);
    const segments = splitText(exp.text);
    for (let i = 0; i < segments.length; i++) {
      const seg = segments[i], label = exp.citation_label + (segments.length > 1 ? ' (bagian ' + (i + 1) + '/' + segments.length + ')' : '');
      const relatedEffects = exp.context?.article === '240' ? [mk[2]] : [];
      const chunkText = label + '\n' + seg.source_excerpt + (relatedEffects.length ? '\n\nStatus hukum berdasarkan Putusan MK:\n' + relatedEffects.map((effect) => effect.text).join('\n') : '');
      chunks.push({
        chunk_id: 'rag-v2:explanation:' + key + ':part-' + (i + 1), document_id: exp.document_id, record_type: 'statute_explanation',
        retrieval_eligible: true, law_id: exp.law_id, article: exp.context.article,
        locator: { type: 'explanation', paragraph: exp.context.paragraph, letter: exp.context.letter, part: i + 1, parts: segments.length },
        text: chunkText, source_excerpt: seg.source_excerpt,
        source_char_start: seg.start, source_char_end: seg.end, source_text_sha256: exp.source_text_sha256,
        citation: { label, official_urls: exp.citation_urls, pdf_pages: exp.source_pdf_pages, source_law_id: exp.source_law_id, source_sha256: exp.source_sha256 },
        review_status: exp.review_status, legal_status: exp.legal_status,
        source_evidence_ref: exp.source_evidence_ref, context_mapping_status: exp.context_mapping_status,
        amendment_item: exp.amendment_item || null, related_legal_effect_ids: relatedEffects.map((effect) => effect.effect_id),
      });
    }
  }
  for (const effect of effects) chunks.push({
    chunk_id: 'rag-v2:effect:' + effect.effect_id, document_id: effect.effect_id,
    record_type: effect.record_type, retrieval_eligible: true, law_id: 'UU-1-2023',
    article: effect.article_ref.match(/pasal-(\d+)/)?.[1] || null,
    locator: { type: effect.record_type }, text: effect.citation_label + '\n' + effect.text,
    source_excerpt: effect.text, source_text_sha256: effect.text_sha256,
    citation: { label: effect.citation_label, official_urls: effect.official_sources.map((x) => x.url),
      pdf_pages: effect.source_pdf_pages || [], source_law_id: effect.source_law_id || null, source_sha256: effect.source_sha256 || null },
    review_status: effect.review_status, legal_status: effect.legal_status, legal_effect: effect.legal_effect,
    source_evidence_ref: effect.source_evidence_ref || null,
  });

  const inputPaths = [
    'source_manifest.json', 'audit/recuration_v2/manifest.json', 'audit/recuration_v2/scope_manifest_v2.json',
    'audit/recuration_v2/validation.json', 'data/curated/normative_units.jsonl', 'data/curated/explanations.jsonl',
    'data/curated/amendments_2026.jsonl', 'data/curated/explanation_changes_2026.jsonl',
    'audit/recuration_v2/recurated_normative_units_v2.jsonl', 'audit/recuration_v2/normative_review_evidence_v2.jsonl',
    'audit/recuration_v2/recurated_explanations.jsonl', 'audit/recuration_v2/source_review_evidence.jsonl',
    'audit/recuration_v2/recurated_amendments_2026.jsonl', 'audit/recuration_v2/amendment_text_review_evidence_v2.jsonl',
    'audit/full_corpus_v1/source_reviews.jsonl', 'audit/full_corpus_v1/source_review_retractions.jsonl',
    'audit/reviews.jsonl', 'audit/full_corpus_v1/primary_pages.jsonl',
    'audit/recuration_v2/evidence_images/UU-1-2023-p345-180dpi.png',
    'audit/recuration_v2/evidence_images/UU-1-2023-p166-300dpi.png',
    'audit/recuration_v2/evidence_images/UU-1-2023-p167-300dpi.png',
    'audit/recuration_v2/rag_snapshot_v2/manual_visual_corrections.jsonl',
    'audit/recuration_v2/rag_snapshot_v2/manual_visual_checks.jsonl',
  ];
  const outputs = ['current_articles.jsonl', 'current_explanations.jsonl', 'legal_effects.jsonl', 'chunks.jsonl'];
  writeJsonl(path.join(OUT, 'current_articles.jsonl'), articleRecords);
  writeJsonl(path.join(OUT, 'current_explanations.jsonl'), currentEx);
  writeJsonl(path.join(OUT, 'legal_effects.jsonl'), effects);
  writeJsonl(path.join(OUT, 'chunks.jsonl'), chunks);
  const manifest = {
    package_name: 'KUHP RAG Snapshot v2', format_version: 2, status: 'rag_ready_snapshot', snapshot_date: SNAPSHOT_DATE,
    legal_currentness_note: 'Snapshot 2026-12-15 consolidates KUHP changes in UU No. 1 Tahun 2026, three final MK decisions that affect KUHP provisions, and two repeals. Pasal 240, Penjelasan Pasal 240, and Pasal 241 are retained only as source text and explicitly marked as having no binding force. The snapshot is not a complete corpus of all Indonesian criminal law.',
    scope: {
      included_law: 'UU No. 1 Tahun 2023 tentang KUHP',
      amendment_law: 'UU No. 1 Tahun 2026 tentang Penyesuaian Pidana; only provisions that amend the KUHP',
      excluded_material: ['other laws changed by UU No. 1 Tahun 2026', 'regional regulations', 'implementing regulations', 'other criminal statutes', 'case law beyond the three reviewed final MK decisions; pending matters are recorded separately in legal_watchlist'],
      effective_from: '2026-01-02', snapshot_date: SNAPSHOT_DATE,
    },
    sources: [
      { id: 'UU-1-2023', title: sourceById.get('UU-1-2023').title, sha256: EXPECTED['UU-1-2023'], pdf_pages: sourceById.get('UU-1-2023').pdf_pages, official_url: BPK23 },
      { id: 'UU-1-2026', title: sourceById.get('UU-1-2026').title, sha256: EXPECTED['UU-1-2026'], pdf_pages: sourceById.get('UU-1-2026').pdf_pages, official_url: BPK26 },
      { id: 'MK-275-PUU-XXIII-2025', decision_date: '2026-08-12', official_urls: [BPK23, 'https://www.mkri.id/perkara/persidangan/putusan?search=275%2FPUU-XXIII%2F2025', MK275] },
      { id: 'MK-27-PUU-XXIV-2026', decision_date: '2026-08-12', official_urls: [BPK23, MK27] },
      { id: 'MK-282-PUU-XXIII-2025', decision_date: '2026-08-28', official_urls: [BPK23, MK282, MK282_PDF] },
    ],
    legal_watchlist: [{
      case_number: '439/PUU-XXIV/2026', topic: 'Penjelasan Pasal 2 ayat (1), Pasal 2 ayat (2), Pasal 2 ayat (3), dan Penjelasan Pasal 2 ayat (3) UU 1/2023',
      status_as_of_snapshot: 'sidang pendahuluan/perbaikan permohonan dilaporkan pada 2026-12-14; belum ada putusan final yang tercatat pada sumber yang diperiksa',
      checked_on: SNAPSHOT_DATE, official_urls: ['https://www.mkri.id/berita/pemohon-uji-aturan-peradilan-adat-pertegas-kerugian-konstitusional-26342'],
    }],
    input_sha256: Object.fromEntries(inputPaths.map((f) => [f, fileSha(f)])),
    output_files: outputs, output_sha256: Object.fromEntries(outputs.map((f) => [f, sha(fs.readFileSync(path.join(OUT, f)))])),
    amendment_counts: { verified_amendment_items: amendOver.length, full_article_texts: replacementByArticle.size,
      existing_articles_replaced: replacementByArticle.size - insertion.length, inserted_articles: insertion.length,
      repealed_articles: deletions.size, explanation_replacements: explanationChanges.length },
    counts: { source_article_targets: articleTargets.length, current_articles: articleRecords.length,
      current_explanations: currentEx.length, legal_effects: effects.length, retrieval_chunks: chunks.length, v2_scope_targets: scope.targets.length,
      articles_without_binding_force: articleRecords.filter((x) => x.legal_status === 'not_in_force_as_of_snapshot').length,
      explanations_without_binding_force: currentEx.filter((x) => x.legal_status === 'not_in_force_as_of_snapshot').length },
    chunking: { strategy: 'One chunk per numbered Ayat; very long Ayat split at printed letter clauses with exact source offsets. Full article text is in current_articles.jsonl.',
      max_source_excerpt_characters: Math.max(...chunks.map((x) => x.source_excerpt.length)),
      text_normalization: 'Trim line edges and collapse horizontal whitespace only; preserve labels and line breaks. A visually evidenced, append-only correction overlay is recorded separately; no generative rewriting.' },
    verification: { included_record_statuses: ['verified_source'], machine_agreement_records: 0, additional_manual_visual_checks: manualChecks.length,
      manual_visual_corrections: manualCorrections.length, independent_second_reviewer_recorded: false, unresolved_or_needs_review_records_in_package: 0 },
    scripts: { builder: 'scripts/build_rag_snapshot_v2.mjs', validator: 'scripts/validate_rag_snapshot_v2.mjs' },
  };
  writeJson(path.join(OUT, 'manifest.json'), manifest);
  console.log(JSON.stringify({ status: 'BUILT', output: 'data/rag/v2', counts: manifest.counts,
    amendment_counts: manifest.amendment_counts, max_chunk_source_chars: manifest.chunking.max_source_excerpt_characters }, null, 2));
} catch (e) {
  console.error('BUILD FAILED: ' + e.message);
  process.exit(1);
}
