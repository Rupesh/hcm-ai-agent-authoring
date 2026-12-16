"""Audit an explicit public-source inventory. Never copy, package, approve or publish."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_FIELDS = {'schemaVersion', 'status', 'license', 'copyright', 'repository', 'contentReview',
                   'provenanceReview', 'installationValidation', 'candidateValidation', 'publicationApproval',
                   'files', 'scannerReviews', 'literalDocuments', 'expectedOfflineTests', 'validationEvidence', 'imageAssets'}
TEXT_SUFFIXES = {'.py', '.md', '.json', '.yaml', '.yml', '.txt', '.example', '.toml'}
SAFE_ROOTS = {'authoring', 'core', 'docs', 'evals', 'governance', 'integrations',
              'knowledge', 'router', 'schemas', 'templates', 'tests', 'release', 'references'}
SAFE_FILES = {'LICENSE', 'README.md', 'AGENTS.md', 'SOUL.md', 'CONTRIBUTING.md',
              'SECURITY.md', 'SUPPORT.md', 'CHANGELOG.md', 'THIRD_PARTY_NOTICES.md',
              '.gitignore', '.gitattributes', 'PROJECT_BRIEF.md'}
SAFE_FILES.add('requirements-dev.txt')
PATTERNS = {
    'private-key': r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
    'credential-literal': r'''(?i)\b(?:access_token|refresh_token|client_secret|password)\s*["']?\s*[:=]\s*["'][A-Za-z0-9_+/.=-]{12,}["']''',
    'installation-path': r'(?i)[A-Z]:[\\/]+(?:Users|D)[\\/]',
    'customer-demo-host': r'(?i)\b[\w.-]+\.oraclepdemos\.com\b',
    'installation-email': r'(?i)\b[\w.+-]+@oracle\.com\b',
    'pilot-reference': r'(?i)project[/\\]pilot[/\\]',
    'historical-fixture-reference': r'evals[/\\]runs[/\\]',
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(data):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('Duplicate inventory key')
            result[key] = value
        return result
    return json.loads(data.decode('utf-8-sig'), object_pairs_hook=unique)


def anchors(text):
    result = set(re.findall(r'<a\s+(?:id|name)=["\']([^"\']+)', text, re.I))
    counts = {}
    for heading in re.findall(r'^ {0,3}#{1,6}\s+(.+?)\s*#*$', text, re.M):
        heading = re.sub(r'\[([^]]+)\]\([^)]+\)', r'\1', heading)
        slug = re.sub(r'[^\w -]', '', heading.lower()).replace(' ', '-')
        n = counts.get(slug, 0)
        counts[slug] = n + 1
        result.add(slug if not n else slug + '-' + str(n))
    return result


def relative(value):
    if not isinstance(value, str) or not value or '\\' in value or ':' in value:
        raise ValueError('Use a nonempty portable relative path')
    path = PurePosixPath(value)
    if path.is_absolute() or PureWindowsPath(value).drive or any(p in {'..', '.'} for p in value.split('/')):
        raise ValueError('Path escapes or aliases the inventory root')
    devices = {'con', 'prn', 'aux', 'nul', 'conin$', 'conout$'} | {
        prefix + digit for prefix in ('com', 'lpt') for digit in '123456789\u00b9\u00b2\u00b3'}
    for part in value.split('/'):
        if (not part or part.endswith(('.', ' ')) or any(ord(c) < 32 or ord(c) == 127 or c in '<>"|?*' for c in part)
                or part.split('.', 1)[0].rstrip(' ').casefold() in devices):
            raise ValueError('Nonportable Windows path alias or reserved name')
    folded = value.casefold()
    public_github = folded in {'.github/pull_request_template.md', '.github/issue_template/bug_report.yml',
                              'release/public/.github/pull_request_template.md', 'release/public/.github/issue_template/bug_report.yml',
                              '.github/workflows/offline.yml', 'release/public/.github/workflows/offline.yml'}
    if value not in REGISTRATION_PATHS and any(not p or p.startswith('.') for p in value.split('/')) and not public_github and folded not in {
            '.gitignore', '.gitattributes', 'release/public/.gitignore', 'release/public/.gitattributes'}:
        raise ValueError('Hidden paths cannot enter the public inventory')
    return path


def allowed(value, source=False, reviewed_image=False):
    p = relative(value)
    value = value.casefold()
    # Public overlays do not make an otherwise private logical location public.
    logical = value.removeprefix('release/public/')
    parts = tuple(x.casefold() for x in p.parts)
    if any(x in {'__pycache__', 'node_modules', 'internal', 'local-setup', '.git'} for x in parts):
        raise ValueError('Private/cache/package content is excluded')
    if any(x.lower() in {'fusion-ai-studio', 'fusion-setup-configuration-registry', 'repo'} for x in parts):
        raise ValueError('External Oracle packages must not enter the inventory')
    if logical.startswith('project/'):
        if p.as_posix() != 'project/sync-soul.ps1' and logical != 'project/readme.md' and not logical.startswith('project/_template/'):
            raise ValueError('Customer workspaces are excluded')
    elif len(parts) == 1:
        if value not in {s.casefold() for s in SAFE_FILES}:
            raise ValueError('Unreviewed root artifact')
    elif parts[0] == '.github' and value in {'.github/pull_request_template.md', '.github/issue_template/bug_report.yml',
                                          '.github/workflows/offline.yml'}:
        pass
    elif p.as_posix() not in REGISTRATION_PATHS and parts[0] not in SAFE_ROOTS:
        raise ValueError('Unreviewed source area')
    if logical.startswith(('docs/reviews/', 'docs/baselines/', 'docs/pilots/', 'evals/runs/')):
        raise ValueError('Internal history and evidence are excluded')
    if logical.startswith('core/auth/') and not (p.name.casefold() == 'readme.md' or p.name.casefold().endswith('.properties.example')):
        raise ValueError('Actual connection files are excluded')
    image = (reviewed_image and logical.startswith('docs/images/') and len(PurePosixPath(logical).parts) == 3
             and re.fullmatch(r'[a-z0-9][a-z0-9-]*\.png', p.name) is not None)
    if p.name.casefold() not in {s.casefold() for s in SAFE_FILES} and p.suffix.casefold() not in TEXT_SUFFIXES and not image and p.as_posix() != 'project/sync-soul.ps1':
        raise ValueError('Binary/archive/unapproved file type')
    if source and value.startswith('references/') and not (
            value in {'references/authoring-practices.md', 'references/source-versions.md',
                      'references/oracle-atlas-26d.md'} or value.startswith('references/licenses/')):
        raise ValueError('Raw/reference material is excluded; use a public authored replacement')
    return p


# Only the two reviewed prompt registrations and their explicit-only policies.
REGISTRATION_PATHS = frozenset(
    f'.agents/skills/speckit-hcm-authoring-{name}/{leaf}'
    for name in ('intake', 'review') for leaf in ('SKILL.md', 'agents/openai.yaml'))


def contained_file(root, value):
    """Reject lexical links/reparse points before resolving or reading bytes."""
    root = Path(root).resolve(strict=True)
    path = root.joinpath(*relative(value).parts)
    for item in (path, *path.parents):
        if item == root:
            break
        if item.is_symlink() or (hasattr(item, 'is_junction') and item.is_junction()):
            raise ValueError('Linked or reparse input is excluded')
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise ValueError('Input escapes its source root')
    return resolved


def source_file(root, value, reviewed_image=False):
    allowed(value, source=True, reviewed_image=reviewed_image)
    resolved = contained_file(root, value)
    allowed(resolved.relative_to(Path(root).resolve(strict=True)).as_posix(), source=True, reviewed_image=reviewed_image)
    return resolved


def audit(root, manifest):
    root = Path(root).resolve(strict=True)
    findings, files, targets, sources = [], [], set(), {}
    reviewed, consumed, review_rows = {}, set(), []
    literal_documents = manifest.get('literalDocuments', []) if isinstance(manifest, dict) else []
    literal_by_target = {}
    images = {}

    def finding(rule, source=None, target=None, line=None):
        item = {'rule': rule, 'severity': 'blocker'}
        for key, value in [('source', source), ('target', target), ('line', line)]:
            if value is not None:
                item[key] = value
        findings.append(item)

    if not isinstance(manifest, dict) or manifest.get('schemaVersion') != '1.0' or not isinstance(manifest.get('files'), list) or not manifest['files']:
        raise ValueError('Explicit versioned nonempty file inventory required')
    if set(manifest) - MANIFEST_FIELDS:
        raise ValueError('Unknown inventory metadata fields')
    # Controls are release content too. No metadata classification can waive a
    # secret or private-location match; reports contain rule names only.
    def strings(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict):
            for key, item in value.items():
                yield key
                yield from strings(item)
        elif isinstance(value, list):
            for item in value:
                yield from strings(item)

    metadata = '\n'.join([json.dumps(manifest, ensure_ascii=False, sort_keys=True), *strings(manifest)])
    for rule, pattern in PATTERNS.items():
        if re.search(pattern, metadata):
            finding('control-metadata-' + rule)
    for entry in manifest.get('imageAssets', []):
        if (not isinstance(entry, dict) or set(entry) != {'target', 'sha256', 'width', 'height', 'review'}
                or not isinstance(entry['target'], str) or not entry['target'].startswith('docs/images/')
                or not entry['target'].endswith('.png') or entry['target'] in images
                or not isinstance(entry['sha256'], str) or not re.fullmatch('[0-9a-f]{64}', entry['sha256'])
                or any(type(entry[k]) is not int or not 0 < entry[k] <= 8192 for k in ('width', 'height'))):
            raise ValueError('Exact pinned PNG review declaration required')
        allowed(entry['target'], reviewed_image=True)
        review = entry['review']
        if (not isinstance(review, dict) or set(review) != {'status', 'reviewer', 'evidence'}
                or review['status'] != 'reviewed' or not isinstance(review['reviewer'], str) or not review['reviewer'].strip()):
            raise ValueError('Actual image review evidence required')
        ev = review['evidence']
        if not isinstance(ev, dict) or set(ev) != {'path', 'sha256', 'quote'}:
            raise ValueError('Pinned textual image review required')
        evidence_path = source_file(root, ev['path'])
        if evidence_path.stat().st_size > 2_000_000:
            raise ValueError('Oversized image review evidence')
        raw = evidence_path.read_bytes()
        if (sha(raw) != ev['sha256'] or not isinstance(ev['quote'], str) or not ev['quote'].strip()
                or ev['quote'] not in raw.decode('utf-8-sig')):
            raise ValueError('Image review evidence changed')
        record = load(raw)
        if (not isinstance(record, dict) or set(record) != {'schemaVersion', 'scope', 'images', 'publicationAuthorized'}
                or record['schemaVersion'] != '1.0' or record['publicationAuthorized'] is not False
                or not isinstance(record['scope'], str) or not record['scope'].strip()
                or not isinstance(record['images'], list) or not record['images']):
            raise ValueError('Structured image review record required')
        review_targets, review_ids = set(), set()
        for reviewed_image in record['images']:
            if (not isinstance(reviewed_image, dict)
                    or set(reviewed_image) != {'id', 'target', 'sha256', 'width', 'height', 'reviewer', 'statement'}
                    or any(not isinstance(reviewed_image[k], str) or not reviewed_image[k].strip()
                           for k in ('id', 'target', 'sha256', 'reviewer', 'statement'))
                    or not re.fullmatch('[0-9a-f]{64}', reviewed_image['sha256'])
                    or any(type(reviewed_image[k]) is not int or not 0 < reviewed_image[k] <= 8192 for k in ('width', 'height'))
                    or reviewed_image['target'] in review_targets or reviewed_image['id'] in review_ids):
                raise ValueError('Invalid or duplicate structured image review')
            allowed(reviewed_image['target'], reviewed_image=True)
            if not reviewed_image['target'].startswith('docs/images/') or not reviewed_image['target'].endswith('.png'):
                raise ValueError('Review must name a documentation PNG')
            review_targets.add(reviewed_image['target'])
            review_ids.add(reviewed_image['id'])
        matches = [r for r in record['images'] if r['target'] == entry['target']]
        if (len(matches) != 1 or any(matches[0][k] != entry[k] for k in ('sha256', 'width', 'height'))
                or matches[0]['reviewer'] != review['reviewer'] or matches[0]['statement'] != ev['quote']):
            raise ValueError('Image visual review is stale or bound to different bytes')
        if not any(r.get('target') == ev['path'] and r.get('sha256') == ev['sha256']
                   for r in manifest['files'] if isinstance(r, dict)):
            raise ValueError('Image review must be included in the public inventory')
        images[entry['target']] = entry
    for entry in literal_documents:
        if (not isinstance(entry, dict) or set(entry) != {'target', 'sha256', 'reason'}
                or not entry['target'].startswith('tests/fixtures/') or not entry['target'].endswith('.md')
                or not isinstance(entry['reason'], str) or not entry['reason'].strip()
                or entry['target'] in literal_by_target):
            raise ValueError('Literal Markdown input must be an exact pinned test fixture')
        allowed(entry['target'])
        literal_by_target[entry['target']] = entry
    for entry in manifest.get('scannerReviews', []):
        if (not isinstance(entry, dict) or set(entry) != {'target', 'rule', 'line', 'lineSha256', 'reason', 'evidence'}
                or entry['rule'] != 'historical-fixture-reference' or type(entry['line']) is not int
                or entry['line'] < 1 or not isinstance(entry['reason'], str) or not entry['reason'].strip()):
            raise ValueError('Only exact, evidence-backed synthetic/exclusion references may be reviewed')
        allowed(entry['target'])
        ev = entry['evidence']
        if not isinstance(ev, dict) or set(ev) != {'path', 'sha256', 'quote'}:
            raise ValueError('Scanner review needs pinned written evidence')
        allowed(ev['path'], source=True)
        evidence = source_file(root, ev['path'])
        raw = evidence.read_bytes()
        if sha(raw) != ev['sha256'] or not ev['quote'] or ev['quote'] not in raw.decode('utf-8-sig'):
            raise ValueError('Scanner classification evidence changed')
        key = (entry['target'], entry['rule'], entry['line'])
        if key in reviewed:
            raise ValueError('Duplicate scanner classification')
        reviewed[key] = entry
    for key in ('contentReview', 'provenanceReview', 'installationValidation', 'candidateValidation', 'publicationApproval'):
        expected = 'approved' if key.endswith('Review') or key == 'publicationApproval' else 'passed'
        if manifest.get(key) != expected:
            finding('pending-' + key)
    if not manifest.get('repository'):
        finding('repository-not-selected')
    if manifest.get('license') != 'MIT':
        finding('license-not-selected')
    for row in manifest['files']:
        if not isinstance(row, dict):
            finding('invalid-inventory-row')
            continue
        source, target = row.get('source'), row.get('target')
        try:
            if set(row) != {'source', 'target', 'sha256', 'component'}:
                raise ValueError('Invalid inventory row')
            if not isinstance(row['component'], str) or not row['component'].strip():
                raise ValueError('Inventory component must be named')
            image = images.get(target)
            if image and (not source.casefold().removeprefix('release/public/').startswith('docs/images/')
                          or PurePosixPath(source).name != PurePosixPath(target).name):
                raise ValueError('Reviewed image source must be the named documentation PNG')
            allowed(source, source=True, reviewed_image=bool(image))
            allowed(target, reviewed_image=bool(image))
            if image and (row['sha256'] != image['sha256'] or not target.endswith('.png')):
                raise ValueError('Image declaration and inventory differ')
            if target.casefold() in targets:
                raise ValueError('Duplicate public target')
            targets.add(target.casefold())
            path = source_file(root, source, reviewed_image=bool(image))
            if not path.is_file() or path.stat().st_size > (5 * 1024 * 1024 if image else 2_000_000):
                raise ValueError('Missing/oversized source')
            data = path.read_bytes()
            if sha(data) != row['sha256']:
                finding('source-fingerprint-changed', source, target)
                continue
            if image:
                spec = importlib.util.spec_from_file_location('_reviewed_png', Path(__file__).with_name('image_assets.py'))
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                module.inspect_png(data, image['width'], image['height'], PATTERNS)
                text = ''  # Binary targets resolve links but never masquerade as scanned prose.
            else:
                text = data.decode('utf-8-sig')
            sources[target] = text
            files.append({'source': source, 'target': target, 'sha256': sha(data), 'bytes': len(data)})
            for rule, pattern in PATTERNS.items():
                for match in re.finditer(pattern, text):
                    line = text.count('\n', 0, match.start()) + 1
                    key = (target, rule, line)
                    classification = reviewed.get(key)
                    if classification and sha(text.splitlines()[line - 1].encode('utf-8')) == classification['lineSha256']:
                        consumed.add(key)
                        review_rows.append({'target': target, 'rule': rule, 'line': line,
                                            'reason': classification['reason']})
                    else:
                        finding(rule, source, target, line)
        except (OSError, ValueError, TypeError, AttributeError):
            # No raw exception/text is echoed: findings may concern sensitive input.
            finding('excluded-invalid-or-unreadable-source', source, target)
    target_paths = {PurePosixPath(t) for t in sources}
    pinned_targets = {r['target']: r['sha256'] for r in files}
    for target, entry in images.items():
        if pinned_targets.get(target) != entry['sha256']:
            finding('stale-or-unselected-image', target=target)
    for target, entry in literal_by_target.items():
        if target not in sources or pinned_targets.get(target) != entry['sha256']:
            finding('stale-literal-document', target=target)
    for target, rule, line in set(reviewed) - consumed:
        finding('stale-scanner-classification', target=target, line=line)
    external = []
    for target, text in sources.items():
        if not target.endswith('.md'):
            continue
        if target in literal_by_target:
            # Frozen input data is still content-scanned and fingerprinted, but
            # embedded source-document links are not public navigation links.
            continue
        for match in re.finditer(r'\]\(([^)]+)\)', text):
            raw_link = match.group(1).strip('<>')
            link, _, fragment = raw_link.partition('#')
            link, fragment = unquote(link), unquote(fragment)
            line = text.count('\n', 0, match.start()) + 1
            if not raw_link or re.match(r'^[a-z]+://|^mailto:', raw_link, re.I):
                continue
            if ' ' in link:
                finding('local-link-needs-review', target=target, line=line)
                continue
            parts = list(PurePosixPath(target).parent.parts) if link else list(PurePosixPath(target).parts)
            outside = False
            for part in PurePosixPath(link).parts:
                if part == '..':
                    if parts: parts.pop()
                    else: outside = True
                elif part != '.': parts.append(part)
            if outside:
                if parts and parts[0] in {'Fusion-Setup-Configuration-Registry', 'fusion-ai-studio'}:
                    external.append({'target': target, 'kind': 'separately-installed-package-link'})
                else: finding('link-outside-public-tree', target=target, line=line)
            elif PurePosixPath(*parts) not in target_paths:
                finding('missing-public-local-link', target=target, line=line)
            elif fragment and str(PurePosixPath(*parts)).endswith('.md') and fragment not in anchors(sources[str(PurePosixPath(*parts))]):
                finding('missing-public-local-anchor', target=target, line=line)
    lifecycle = {'pending-contentReview', 'pending-provenanceReview', 'pending-installationValidation',
                 'pending-candidateValidation', 'pending-publicationApproval', 'repository-not-selected'}
    technical = [r for r in findings if r['rule'] not in lifecycle]
    return {'schemaVersion': '1.0', 'status': 'blocked' if findings else 'ready_for_maintainer_review',
            'publicationAuthorized': False, 'selectedFiles': len(manifest['files']), 'checkedFiles': len(files),
            'files': files, 'findings': findings, 'externalPackageLinks': external,
            'technicalReady': not technical, 'technicalFindings': len(technical), 'reviewedMatches': review_rows,
            'literalDocuments': literal_documents,
            'limit': 'Heuristic source/link/heading review; no rights/privacy/semantic approval, clean installation, Git history audit or publication.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        manifest_path = args.manifest.resolve(strict=True)
        if not manifest_path.is_relative_to(ROOT / 'release') or manifest_path.suffix != '.json':
            raise ValueError('Use a release-local JSON inventory')
        raw = manifest_path.read_bytes()
        result = audit(ROOT, load(raw))
        result['manifestSha256'] = sha(raw)
        # Reports never overwrite another run or enter either external package root.
        output = args.output.resolve()
        permitted = ROOT / 'project/local-setup/community-release'
        if not output.is_relative_to(permitted) or output == permitted:
            raise ValueError('Use a fresh run directory below private community-release output')
        output.mkdir(parents=True, exist_ok=False)
        (output / 'audit.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        print(json.dumps({'status': result['status'], 'selectedFiles': result['selectedFiles'],
                          'checkedFiles': result['checkedFiles'], 'findings': len(result['findings']),
                          'publicationAuthorized': False}))
        return 0 if not result['findings'] else 2
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        print(json.dumps({'status': 'blocked', 'reason': 'Invalid/unreadable inventory or unsafe/existing report destination', 'publicationAuthorized': False}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
