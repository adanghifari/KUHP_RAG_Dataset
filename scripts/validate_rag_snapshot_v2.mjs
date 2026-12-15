import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const ROOT = path.resolve(process.argv[2] || '.');
const DATA = path.join(ROOT, 'data', 'rag', 'v2');
const AUDIT = path.join(ROOT, 'audit', 'recuration_v2', 'rag_snapshot_v2');
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const shaText = (s) => sha(Buffer.from(s, 'utf8'));
const readJson = (f) => JSON.parse(fs.readFileSync(f, 'utf8'));
const readJsonl = (f) => fs.readFileSync(f, 'utf8').split(/\r?\n/).filter(Boolean).map(JSON.parse);
const fileSha = (f) => sha(fs.readFileSync(f));
const checks = [];
const check = (name, ok, detail = null) => checks.push({ name, status: ok ? 'PASS' : 'FAIL', detail });
const clean = (s) => String(s ?? '').replace(/\r\n?/g, '\n').split('\n').map((x) => x.replace(/[\t ]+/g, ' ').trim()).join('\n').replace(/\n{3,}/g, '\n\n').trim();

try {
  const manifest = readJson(path.join(DATA, 'manifest.json'));
  const articles = readJsonl(path.join(DATA, 'current_articles.jsonl'));
  const explanations = readJsonl(path.join(DATA, 'current_explanations.jsonl'));
  const effects = readJsonl(path.join(DATA, 'legal_effects.jsonl'));
  const chunks = readJsonl(path.join(DATA, 'chunks.jsonl'));
  const sourceManifest = readJson(path.join(ROOT, 'source_manifest.json'));
  const expectedHashes = {
    'UU-1-2023': '975fc86cfa63204ee21810cb7a99918c3a16b5fd47e58dadd9562c5ff3f1dfa0',
    'UU-1-2026': '30093fb70627df6a22327bb58a959502634d4efc110cd931291dd135b6eef389',
  };
  const manualCorrections = readJsonl(path.join(AUDIT, 'manual_visual_corrections.jsonl'));
  const manualChecks = readJsonl(path.join(AUDIT, 'manual_visual_checks.jsonl'));
  const curatedNormative = readJsonl(path.join(ROOT, 'data', 'curated', 'normative_units.jsonl'));
  const primaryPages = readJsonl(path.join(ROOT, 'audit', 'full_corpus_v1', 'primary_pages.jsonl'));
  const primaryPageBy = new Map(primaryPages.map((x) => [x.law_id + ':' + x.pdf_page, x]));
  const inputMismatches = [];
  for (const [file, expected] of Object.entries(manifest.input_sha256 || {})) {
    const full = path.join(ROOT, file);
    if (!fs.existsSync(full) || fileSha(full) !== expected) inputMismatches.push(file);
  }
  check('all input hashes unchanged', inputMismatches.length === 0, inputMismatches);
  const pdfMismatches = [];
  for (const [id, expected] of Object.entries(expectedHashes)) {
    const src = sourceManifest.sources.find((x) => x.id === id);
    if (!src || src.sha256 !== expected || fileSha(path.join(ROOT, src.local_path)) !== expected) pdfMismatches.push(id);
  }
  check('frozen source PDF hashes', pdfMismatches.length === 0, pdfMismatches);
  const outputMismatches = [];
  for (const [file, expected] of Object.entries(manifest.output_sha256 || {})) {
    const full = path.join(DATA, file);
    if (!fs.existsSync(full) || fileSha(full) !== expected) outputMismatches.push(file);
  }
  check('package output hashes', outputMismatches.length === 0, outputMismatches);

  const ids = (xs, field) => xs.map((x) => x[field]);
  const unique = (xs) => new Set(xs).size === xs.length;
  check('article count and unique IDs', articles.length === 623 && unique(ids(articles, 'document_id')), { rows: articles.length, unique: unique(ids(articles, 'document_id')) });
  check('repealed articles absent; inserted 599A present', articles.some((x) => x.article === '599A') && !articles.some((x) => ['615', '616'].includes(x.article)), {
    has_599A: articles.some((x) => x.article === '599A'), has_615: articles.some((x) => x.article === '615'), has_616: articles.some((x) => x.article === '616'),
  });
  check('article records verified, nonempty, source-cited', articles.every((x) => x.review_status === 'verified_source' && x.text.trim() && x.source_pdf_pages?.length && x.source_evidence_ref && x.citation_urls?.length), null);
  check('article content hashes', articles.every((x) => shaText(x.text) === x.text_sha256), null);
  const changedArticles = articles.filter((x) => x.source_law_id === 'UU-1-2026');
  const inserted = changedArticles.filter((x) => x.amendment_item?.operation === 'pasal_disisipkan');
  check('48 amended articles and 1 insertion', changedArticles.length === 49 && inserted.length === 1, { changed: changedArticles.length, inserted: inserted.length });

  check('explanation count and unique IDs', explanations.length === 937 && unique(ids(explanations, 'document_id')), { rows: explanations.length });
  check('explanations verified, nonempty, source-cited', explanations.every((x) => x.review_status === 'verified_source' && x.text.trim() && x.source_pdf_pages?.length && x.source_evidence_ref && x.citation_urls?.length), null);
  check('explanation content hashes', explanations.every((x) => shaText(x.text) === x.text_sha256 && x.source_text_sha256), null);
  const replacements = explanations.filter((x) => x.source_law_id === 'UU-1-2026');
  check('four current explanation replacements', replacements.length === 4 && replacements.every((x) => x.context_mapping_status === 'amendment_replacement_verified'), { rows: replacements.length });
  check('repealed Pasal 48/433/458/466 explanation source units are not current duplicates',
    !explanations.some((x) => ['UU-1-2023:penjelasan:pasal-48','UU-1-2023:penjelasan:pasal-433:ayat-3','UU-1-2023:penjelasan:pasal-458:ayat-1','UU-1-2023:penjelasan:pasal-466:ayat-1'].includes(x.source_unit_id)), null);

  const court = effects.filter((x) => x.record_type === 'constitutional_court_effect');
  const repeals = effects.filter((x) => x.record_type === 'repeal_notice');
  check('three court effects and two repeal notices', effects.length === 5 && court.length === 3 && repeals.length === 2, { effects: effects.length, court: court.length, repeals: repeals.length });
  check('legal effects verified and source-linked', effects.every((x) => x.review_status === 'verified_source' && x.text.trim() && x.official_sources?.length && x.citation_label), null);
  const mk282 = 'legal-effect:mk-282-puu-xxiii-2025:pasal-240-241';
  const wholeStruckArticles = articles.filter((x) => ['240', '241'].includes(x.article));
  const struckExplanationChunks = chunks.filter((x) => x.record_type === 'statute_explanation' && x.article === '240');
  check('court effects are attached and whole struck provisions are marked',
    chunks.some((x) => x.article === '220' && x.related_legal_effect_ids?.includes('legal-effect:mk-275-puu-xxiii-2025:pasal-220-ayat-1') && x.text.includes('Presiden dan/atau Wakil Presiden')) &&
    chunks.some((x) => x.article === '237' && x.related_legal_effect_ids?.includes('legal-effect:mk-27-puu-xxiv-2026:pasal-237-huruf-c') && x.text.includes('huruf c')) &&
    wholeStruckArticles.length === 2 && wholeStruckArticles.every((x) => x.legal_status === 'not_in_force_as_of_snapshot') &&
    ['240', '241'].every((n) => chunks.some((x) => x.article === n && x.related_legal_effect_ids?.includes(mk282) && x.text.includes('tidak mempunyai kekuatan hukum mengikat'))) &&
    struckExplanationChunks.length > 0 && struckExplanationChunks.every((x) => x.legal_status === 'not_in_force_as_of_snapshot' && x.related_legal_effect_ids?.includes(mk282) && x.text.includes('tidak mempunyai kekuatan hukum mengikat')),
    { struck_articles: wholeStruckArticles.map((x) => ({ article: x.article, legal_status: x.legal_status })), struck_explanation_chunks: struckExplanationChunks.length });

  check('chunk IDs unique and all retrieval eligible', chunks.length === manifest.counts.retrieval_chunks && unique(ids(chunks, 'chunk_id')) && chunks.every((x) => x.retrieval_eligible && x.text.trim() && x.review_status === 'verified_source'), { rows: chunks.length, unique: unique(ids(chunks, 'chunk_id')) });
  const articleCoverageErrors = [];
  for (const a of articles) {
    const parts = chunks.filter((x) => x.document_id === a.document_id && x.record_type === 'statute_article').sort((x, y) => x.source_char_start - y.source_char_start);
    let cursor = 0;
    for (const c of parts) {
      if (c.source_char_start !== cursor || c.source_char_end <= c.source_char_start || a.text.slice(c.source_char_start, c.source_char_end) !== c.source_excerpt) articleCoverageErrors.push(a.article + ':' + cursor);
      cursor = c.source_char_end;
    }
    if (cursor !== a.text.length) articleCoverageErrors.push(a.article + ':coverage=' + cursor + '/' + a.text.length);
  }
  check('article chunk source ranges cover each statute text exactly', articleCoverageErrors.length === 0, articleCoverageErrors.slice(0, 20));
  const explanationCoverageErrors = [];
  for (const e of explanations) {
    const parts = chunks.filter((x) => x.document_id === e.document_id && x.record_type === 'statute_explanation').sort((x, y) => x.source_char_start - y.source_char_start);
    let cursor = 0;
    for (const c of parts) {
      if (c.source_char_start !== cursor || c.source_char_end <= c.source_char_start || e.text.slice(c.source_char_start, c.source_char_end) !== c.source_excerpt) explanationCoverageErrors.push(e.document_id + ':' + cursor);
      cursor = c.source_char_end;
    }
    if (cursor !== e.text.length) explanationCoverageErrors.push(e.document_id + ':coverage=' + cursor + '/' + e.text.length);
  }
  check('explanation chunk source ranges cover each text exactly', explanationCoverageErrors.length === 0, explanationCoverageErrors.slice(0, 20));
  const maxSourceChars = Math.max(...chunks.map((x) => x.source_excerpt.length));
  check('chunk source excerpt size at most 3500 characters', maxSourceChars <= 3500, maxSourceChars);
  check('package has no needs_review or machine_agreement records',
    [...articles, ...explanations, ...effects, ...chunks].every((x) => x.review_status === 'verified_source'), null);

  const correctionErrors = [];
  const correctionReviewIds = new Set();
  for (const row of manualCorrections) {
    try {
      if (row.review_status !== 'verified_source' || row.review_scope !== 'complete_unit_text_and_boundary' || !row.reviewer || !row.reviewed_at) throw new Error(row.unit_id + ': incomplete review metadata');
      if (row.law_id !== 'UU-1-2023' || row.source_sha256 !== expectedHashes['UU-1-2023']) throw new Error(row.unit_id + ': source hash or law mismatch');
      if (correctionReviewIds.has(row.review_id)) throw new Error('duplicate correction review_id ' + row.review_id);
      correctionReviewIds.add(row.review_id);
      if (!Array.isArray(row.source_spans) || !row.source_spans.length || JSON.stringify([...new Set(row.source_spans.map((x) => x.pdf_page))].sort((a,b)=>a-b)) !== JSON.stringify([...row.pdf_pages].sort((a,b)=>a-b))) throw new Error(row.unit_id + ': source span pages mismatch');
      for (const span of row.source_spans) {
        const page = primaryPageBy.get(row.law_id + ':' + span.pdf_page);
        if (!page) throw new Error(row.unit_id + ': missing source page ' + span.pdf_page);
        const lineCount = String(page.raw_text || '').split(/\r?\n/).length;
        if (span.line_start < 1 || span.line_end < span.line_start || span.line_end > lineCount) throw new Error(row.unit_id + ': invalid span on p.' + span.pdf_page);
      }
      if (!Array.isArray(row.source_images) || row.source_images.length !== row.pdf_pages.length) throw new Error(row.unit_id + ': missing source page images');
      for (const image of row.source_images) {
        const imagePath = path.join(ROOT, image.path);
        if (!fs.existsSync(imagePath) || fileSha(imagePath) !== image.sha256) throw new Error(row.unit_id + ': evidence image hash mismatch ' + image.path);
        if (!row.pdf_pages.includes(image.pdf_page) || image.render_dpi !== 300) throw new Error(row.unit_id + ': image page/DPI metadata mismatch');
      }
      const source = curatedNormative.find((x) => x.unit_id === row.unit_id);
      if (!source || source.source_sha256 !== row.source_sha256) throw new Error(row.unit_id + ': curated source unit missing/mismatch');
      let text = clean(source.text);
      for (const correction of row.corrections || []) {
        const matches = text.split(correction.before).length - 1;
        if (matches !== 1) throw new Error(row.unit_id + ': ' + correction.correction_id + ' expected 1 match, got ' + matches);
        text = text.replace(correction.before, correction.after);
      }
      if (text !== row.verified_text || shaText(text) !== row.verified_text_sha256) throw new Error(row.unit_id + ': corrected text/hash mismatch');
      for (const artifact of ['nalkah', '-t67-', 'dikehendali', 'bersama-sarna']) if (text.includes(artifact)) throw new Error(row.unit_id + ': extraction artifact remains: ' + artifact);
      if (!text.includes('sumber nafkah\nutama seseorang;') || !text.includes('tidak diketahui atau tidak dikehendaki') || !text.includes('bersama-sama dan bersekutu')) throw new Error(row.unit_id + ': expected corrected phrases missing');
    } catch (e) { correctionErrors.push(String(e.message || e)); }
  }
  check('manual correction ledger matches source PDF pages, images, exact text and hashes', manualCorrections.length === 1 && correctionErrors.length === 0, correctionErrors);
  const pasal477Correction = manualCorrections.find((x) => x.unit_id === 'UU-1-2023:pasal-477');
  const pasal477 = articles.find((x) => x.article === '477');
  const pasal477Chunks = chunks.filter((x) => x.document_id === 'KUHP:current:pasal-477');
  const manualCheckEntry = pasal477Correction && manualChecks.find((x) => x.review_id === pasal477Correction.review_id);
  check('Pasal 477 article and all retrieval chunks use the visual correction', Boolean(pasal477Correction && pasal477 && manualCheckEntry &&
    pasal477.text === pasal477Correction.verified_text && pasal477.text_sha256 === pasal477Correction.verified_text_sha256 &&
    pasal477.prior_source_evidence_ref && pasal477.source_evidence_ref === 'audit/recuration_v2/rag_snapshot_v2/manual_visual_checks.jsonl#' + pasal477Correction.review_id &&
    pasal477.manual_visual_correction_id === pasal477Correction.review_id && pasal477Chunks.length > 0 &&
    pasal477Chunks.every((x) => x.manual_visual_correction_id === pasal477Correction.review_id && x.source_evidence_ref === pasal477.source_evidence_ref &&
      !['nalkah','-t67-','dikehendali','bersama-sarna'].some((bad) => x.source_excerpt.includes(bad))) &&
    manualCheckEntry.verified_text === pasal477Correction.verified_text), {
      found_article: Boolean(pasal477), correction_chunks: pasal477Chunks.length,
      correction_id: pasal477Correction?.review_id || null,
    });
  check('manifest reports visual review and correction counts', manifest.verification?.additional_manual_visual_checks === manualChecks.length &&
    manifest.verification?.manual_visual_corrections === manualCorrections.length, {
      manual_visual_checks: manualChecks.length, manifest_checks: manifest.verification?.additional_manual_visual_checks,
      corrections: manualCorrections.length, manifest_corrections: manifest.verification?.manual_visual_corrections,
    });

  const result = {
    validator: 'validate_rag_snapshot_v2.mjs', status: checks.every((x) => x.status === 'PASS') ? 'PASS' : 'FAIL',
    interpretation: 'Checks source hashes, provenance links, current-law consolidation, chunk coverage and citation metadata. Does not certify legal advice quality or completeness beyond the declared snapshot scope.',
    snapshot_date: manifest.snapshot_date,
    summary: { articles: articles.length, explanations: explanations.length, legal_effects: effects.length,
      retrieval_chunks: chunks.length, max_source_excerpt_characters: maxSourceChars,
      article_changes_2026: changedArticles.length, explanation_replacements_2026: replacements.length,
      court_effects: court.length, repeals: repeals.length,
      articles_without_binding_force: articles.filter((x) => x.legal_status === 'not_in_force_as_of_snapshot').length,
      explanations_without_binding_force: explanations.filter((x) => x.legal_status === 'not_in_force_as_of_snapshot').length },
    failed_checks: checks.filter((x) => x.status !== 'PASS'), checks,
  };
  const out = path.join(AUDIT, 'validation.json');
  fs.writeFileSync(out, JSON.stringify(result, null, 2) + '\n', 'utf8');
  fs.writeFileSync(path.join(DATA, 'validation.json'), JSON.stringify(result, null, 2) + '\n', 'utf8');
  console.log(JSON.stringify({ status: result.status, summary: result.summary, failed_checks: result.failed_checks, report: path.relative(ROOT, out) }, null, 2));
  if (result.status !== 'PASS') process.exitCode = 1;
} catch (e) {
  console.error('VALIDATION FAILED: ' + e.message);
  process.exit(1);
}
