"""Scope allowlist and designer-only Windows administration. No chat identity claims.

Default HCM policy is usable without enrolment; scope changes are not. Deployment
must protect this code/install and separate business-user and designer OS accounts.
"""
import argparse
import base64
import csv
import ctypes
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import uuid

BASELINE = Path(__file__).with_name('scope-policy.json')
ADMINS = {'S-1-5-18', 'S-1-5-32-544'}
WRITE_MASK = 2 | 4 | 16 | 64 | 256 | 65536 | 262144 | 524288 | 0x10000000 | 0x40000000
SID = re.compile(r'S-1-\d+(?:-\d+)+\Z')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate scope-policy key')
        result[key] = value
    return result


def obj(data):
    value = json.loads(data.decode('utf-8-sig'), object_pairs_hook=unique)
    if not isinstance(value, dict):
        raise ValueError('Scope document must be an object')
    return value


def windows_folder(common=False):
    if os.name != 'nt':
        raise ValueError('Windows designer identity adapter is unavailable')
    buffer = ctypes.create_unicode_buffer(32768)
    if common:
        if ctypes.windll.shell32.SHGetFolderPathW(None, 0x23, None, 0, buffer) != 0:
            raise ValueError('Cannot resolve the OS common application-data directory')
    elif not ctypes.windll.kernel32.GetWindowsDirectoryW(buffer, len(buffer)):
        raise ValueError('Cannot resolve the OS Windows directory')
    return Path(buffer.value)


def protected_root():
    # No environment variable, registry argument or case-local override.
    return windows_folder(True) / 'HcmAgentAuthoring' if os.name == 'nt' else Path('/etc/hcm-agent-authoring')


def powershell_json(script):
    executable = windows_folder() / 'System32/WindowsPowerShell/v1.0/powershell.exe'
    # Never auto-load modules from an inherited/user-controlled PSModulePath.
    prefix = "$ErrorActionPreference='Stop'; $env:PSModulePath=[IO.Path]::Combine($PSHOME,'Modules'); "
    encoded = base64.b64encode((prefix + script).encode('utf-16le')).decode('ascii')
    try:
        result = subprocess.run([str(executable), '-NoProfile', '-NonInteractive', '-EncodedCommand', encoded],
                                check=True, capture_output=True, timeout=20)
    except subprocess.SubprocessError as exc:
        raise ValueError('Cannot verify the protected scope ACL; operation blocked') from exc
    return obj(result.stdout)


def acl_description(path):
    encoded = base64.b64encode(str(path).encode('utf-8')).decode('ascii')
    return powershell_json("$p=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('" + encoded + "')); "
        "$a=Get-Acl -LiteralPath $p; "
        "$raw=[System.Security.AccessControl.RawSecurityDescriptor]::new($a.GetSecurityDescriptorBinaryForm(),0); "
        "@{owner=$a.GetOwner([System.Security.Principal.SecurityIdentifier]).Value; "
        "nullDacl=($null -eq $raw.DiscretionaryAcl); rules=@($a.GetAccessRules($true,$true,[System.Security.Principal.SecurityIdentifier]) | "
        "ForEach-Object { @{sid=$_.IdentityReference.Value; allow=($_.AccessControlType -eq 'Allow'); rights=[long]$_.FileSystemRights} })} | ConvertTo-Json -Depth 5 -Compress")


def require_protected(path, writers):
    if not path.exists() or path.is_symlink() or (hasattr(path, 'is_junction') and path.is_junction()):
        raise ValueError('Missing/reparse scope authority or policy path')
    acl = acl_description(path)
    if acl.get('owner') not in writers or acl.get('nullDacl') is not False or not isinstance(acl.get('rules'), list):
        raise ValueError('Scope path lacks a trusted owner or explicit ACL')
    for rule in acl['rules']:
        if type(rule.get('allow')) is not bool or type(rule.get('rights')) is not int:
            raise ValueError('Invalid scope ACL evidence')
        # Deliberately conservative: a deny ACE never excuses a broad allow ACE.
        if rule['allow'] and rule['rights'] & WRITE_MASK and rule.get('sid') not in writers:
            raise ValueError('Scope authority/policy is writable by an untrusted principal')


def current_sid():
    executable = windows_folder() / 'System32/whoami.exe'
    result = subprocess.run([str(executable), '/user', '/fo', 'csv', '/nh'], check=True, capture_output=True, timeout=10)
    rows = list(csv.reader(io.StringIO(result.stdout.decode('utf-8-sig', errors='replace'))))
    if len(rows) != 1 or len(rows[0]) != 2 or not SID.fullmatch(rows[0][1]):
        raise ValueError('Cannot verify the current Windows token SID')
    return rows[0][1]


def validate_policy(policy):
    if set(policy) != {'schemaVersion','deploymentId','version','allowedDomains'} or policy['schemaVersion'] != '1.0':
        raise ValueError('Invalid scope policy shape')
    domains = policy['allowedDomains']
    if (not isinstance(policy['deploymentId'], str) or not policy['deploymentId'].strip() or type(policy['version']) is not int or policy['version'] < 1
            or not isinstance(domains, list) or not domains or any(not isinstance(d,str) or not re.fullmatch(r'fusion_[a-z][a-z0-9_]*',d) for d in domains)
            or len(domains) != len(set(domains)) or 'fusion_hcm' not in domains):
        raise ValueError('Invalid scope policy version or domain allowlist')


def load_active(reader=None, *, allow_pending=False):
    read = reader or (lambda p: p.read_bytes())
    root = protected_root()
    authority_path, policy_path = root/'authority.json', root/'scope/policy.json'
    if not authority_path.exists() and not policy_path.exists() and not root.exists():
        data = read(BASELINE)
        policy = obj(data)
        validate_policy(policy)
        if policy['allowedDomains'] != ['fusion_hcm'] or policy['deploymentId'] != 'baseline-locked' or policy['version'] != 1:
            raise ValueError('Bundled baseline must remain HCM-only; use designer administration')
        return {'mode':'baseline_locked','policy':policy,'sha256':sha(data),'designerEnrolled':False}
    require_protected(root, ADMINS)
    require_protected(authority_path, ADMINS)
    authority = obj(read(authority_path))
    if (set(authority) != {'schemaVersion','deploymentId','designerSid'} or authority['schemaVersion'] != '1.0'
            or not isinstance(authority['designerSid'],str) or not SID.fullmatch(authority['designerSid'])
            or authority['designerSid'] in ADMINS or not isinstance(authority['deploymentId'],str) or not authority['deploymentId'].strip()
            or authority['deploymentId'] == 'baseline-locked'):
        raise ValueError('Enrol one explicit individual designer SID through the administrator')
    writers = ADMINS | {authority['designerSid']}
    require_protected(root/'scope', writers)
    require_protected(policy_path, writers)
    if (root/'scope/pending.json').exists() and not allow_pending:
        raise ValueError('Scope change interrupted: designer reconciliation required')
    data = read(policy_path)
    policy = obj(data)
    validate_policy(policy)
    if policy['deploymentId'] != authority['deploymentId']:
        raise ValueError('Scope policy belongs to a different deployment')
    return {'mode':'protected_windows','policy':policy,'sha256':sha(data),'designerEnrolled':True,'authority':authority}


def check_case(workspace, manifest, snapshot=None):
    active = load_active(snapshot.read if snapshot else None)
    record = manifest.get('scope')
    if not isinstance(record,dict) or set(record) != {'domain','purpose','policySha256','evidence'}:
        raise ValueError('Classify and review the case scope against the active policy; legacy cases need explicit migration')
    if record['domain'] not in active['policy']['allowedDomains'] or record['purpose'] not in {'agent_authoring','framework_support'}:
        raise ValueError('Outside approved HCM AI Agent authoring scope; only the enrolled designer may change policy')
    if record['policySha256'] != active['sha256']:
        raise ValueError('Scope policy changed: reassess scope and obtain current exact-version instruction review')
    refs = record['evidence']
    if not isinstance(refs,list) or not refs or any(not isinstance(p,str) or not p for p in refs) or len(refs) != len(set(refs)):
        raise ValueError('Scope classification needs reviewed subject evidence')
    subjects = {r['path']:r['sha256'] for r in manifest.get('instructionContract',{}).get('subjects',[])}
    for ref in refs:
        path = Path(ref)
        if path.is_absolute() or ':' in ref or '\\' in ref or '..' in path.parts or ref not in subjects:
            raise ValueError('Scope evidence must be a fingerprinted instruction subject')
        path = (Path(workspace)/path).resolve(strict=True)
        if not path.is_relative_to(Path(workspace).resolve()):
            raise ValueError('Scope evidence escapes its case')
        data = snapshot.read(path) if snapshot else path.read_bytes()
        if sha(data) != subjects[ref]:
            raise ValueError('Scope evidence changed')
    return {'status':'pass','domain':record['domain'],'policySha256':active['sha256'],'policyMode':active['mode'],
            'designerEnrolled':active['designerEnrolled'], 'limit':'Declared domain/evidence check, not an independent semantic classifier or proof of protected deployment.'}


def check_workspace(workspace):
    workspace = Path(workspace).resolve(strict=True)
    manifest_path = workspace/'readiness.json'
    if manifest_path.resolve(strict=True).parent != workspace:
        raise ValueError('Scope manifest must remain case-local')
    return check_case(workspace, obj(manifest_path.read_bytes()))


def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode('utf-8')


def atomic_write(path, data):
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix='.scope-')
    try:
        with os.fdopen(descriptor,'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary,path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def administration(proposal=None, *, recover=False):
    active = load_active(allow_pending=recover)
    if not active['designerEnrolled']:
        raise ValueError('Designer enrolment and protected Windows deployment are required; chat approval is insufficient')
    actor = current_sid()
    if actor != active['authority']['designerSid']:
        raise ValueError('Current Windows identity is not the enrolled solution designer')
    directory = protected_root()/'scope'
    writers = ADMINS | {actor}
    require_protected(directory/'history',writers)
    lock = directory/'change.lock'
    try:
        fd = os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    except FileExistsError as exc:
        raise ValueError('Scope administration lock exists; administrator must reconcile the interrupted writer first') from exc
    os.close(fd)
    try:
        current = load_active(allow_pending=recover)
        if current['sha256'] != active['sha256'] or current['authority'] != active['authority']:
            raise ValueError('Scope authority or policy changed during administration')
        pending = directory/'pending.json'
        if recover:
            require_protected(pending,writers)
            receipt = obj(pending.read_bytes())
            if receipt.get('deploymentId') != active['policy']['deploymentId'] or active['sha256'] not in {receipt.get('before'),receipt.get('after')}:
                raise ValueError('Cannot reconcile scope change with current policy; administrator investigation required')
            receipt['state'] = 'committed' if active['sha256'] == receipt['after'] else 'not_applied'
        else:
            if not isinstance(proposal,dict) or set(proposal) != {'expectedPolicySha256','allowedDomains','reason'} or not isinstance(proposal['reason'],str) or not proposal['reason'].strip():
                raise ValueError('Scope proposal requires only expectedPolicySha256, allowedDomains and reason; identity claims are not accepted')
            if proposal['expectedPolicySha256'] != active['sha256']:
                raise ValueError('Stale scope change proposal')
            policy = {**active['policy'],'version':active['policy']['version']+1,'allowedDomains':proposal['allowedDomains']}
            validate_policy(policy)
            data = encode(policy)
            receipt = {'id':str(uuid.uuid4()),'deploymentId':policy['deploymentId'],'actorSid':actor,'time':datetime.now(timezone.utc).isoformat(),
                       'reason':proposal['reason'],'before':active['sha256'],'after':sha(data),'state':'prepared'}
            with pending.open('xb') as stream:
                stream.write(encode(receipt))
                stream.flush()
                os.fsync(stream.fileno())
            atomic_write(directory/'policy.json',data)
            receipt['state'] = 'committed'
        if not isinstance(receipt.get('id'),str) or str(uuid.UUID(receipt['id'])) != receipt['id']:
            raise ValueError('Invalid scope receipt identity')
        atomic_write(pending,encode(receipt))
        # Exclusive publication of history; no overwrite of an earlier receipt.
        target = directory/'history'/(receipt['id']+'.json')
        os.link(pending,target)
        pending.unlink()
        return {'status':receipt['state'],'policySha256':receipt['after'] if receipt['state']=='committed' else receipt['before'],
                'receiptId':receipt['id'],'grantsBusinessExecution':False}
    finally:
        lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',choices=['status','change','recover'])
    parser.add_argument('--proposal',type=Path)
    args = parser.parse_args()
    try:
        if args.operation == 'status':
            active = load_active()
            result = {k:active[k] for k in ('mode','policy','sha256','designerEnrolled')}
            result['prerequisites'] = 'Protect installation and enrol a separate verified designer OS account; same-account chat users cannot be distinguished.'
        else:
            if (args.operation=='change') != (args.proposal is not None):
                raise ValueError('Only change requires --proposal; no identity/role/path override is accepted')
            proposal = obj(args.proposal.read_bytes()) if args.proposal else None
            result = administration(proposal,recover=args.operation=='recover')
        print(json.dumps(result,indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status':'blocked','reason':str(exc)}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
