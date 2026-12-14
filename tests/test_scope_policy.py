"""Designer-scope regressions use synthetic identities; no ACLs/identities changed."""
import copy
import base64
import json
from pathlib import Path
import tempfile
import subprocess
import unittest
from unittest.mock import patch, Mock

from core import scope_policy as scope
from core import builder_controls
import test_readiness as fixtures

DESIGNER = 'S-1-5-21-111-222-333-1001'
BUSINESS = 'S-1-5-21-111-222-333-1002'


class ScopePolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)/'protected'
        self.addCleanup(patch.stopall)
        patch.object(scope,'protected_root',return_value=self.root).start()

    def deploy(self):
        (self.root/'scope/history').mkdir(parents=True)
        self.authority = {'schemaVersion':'1.0','deploymentId':'synthetic-deployment','designerSid':DESIGNER}
        (self.root/'authority.json').write_bytes(scope.encode(self.authority))
        self.policy = {'schemaVersion':'1.0','deploymentId':'synthetic-deployment','version':1,'allowedDomains':['fusion_hcm']}
        (self.root/'scope/policy.json').write_bytes(scope.encode(self.policy))
        patch.object(scope,'require_protected').start()
        patch.object(scope,'current_sid',return_value=DESIGNER).start()

    def proposal(self):
        return {'expectedPolicySha256':scope.load_active()['sha256'],'allowedDomains':['fusion_hcm','fusion_procurement'],
                'reason':'Synthetic designer-reviewed extension; no runtime permission'}

    def test_default_hcm_only_and_no_automatic_designer_enrolment(self):
        value = scope.load_active()
        self.assertEqual(value['policy']['allowedDomains'],['fusion_hcm'])
        self.assertFalse(value['designerEnrolled'])
        with self.assertRaisesRegex(ValueError,'enrolment'):
            scope.administration({'designer':True})

    def test_partial_deployment_does_not_fallback(self):
        self.root.mkdir()
        with self.assertRaises(ValueError):
            scope.load_active()

    def test_domain_wildcards_and_duplicate_json_rejected(self):
        for domains in (['*'],['fusion_hcm','*'],['fusion_hcm','fusion_hcm']):
            with self.assertRaises(ValueError):
                scope.validate_policy({'schemaVersion':'1.0','deploymentId':'test','version':1,'allowedDomains':domains})
        with self.assertRaises(ValueError):
            scope.obj(b'{"designer":false,"designer":true}')

    def test_business_os_identity_cannot_change_policy(self):
        self.deploy()
        proposal = self.proposal()
        with patch.object(scope,'current_sid',return_value=BUSINESS):
            with self.assertRaisesRegex(ValueError,'not the enrolled'):
                scope.administration(proposal)
        self.assertEqual(scope.load_active()['policy']['version'],1)
        self.assertFalse((self.root/'scope/pending.json').exists())

    def test_chat_identity_fields_and_stale_proposals_rejected(self):
        self.deploy()
        for field in ('identity','designerSid','roles','isDesigner'):
            value = self.proposal()
            value[field] = DESIGNER
            with self.assertRaises(ValueError):
                scope.administration(value)
        value = self.proposal()
        value['expectedPolicySha256'] = '0'*64
        with self.assertRaisesRegex(ValueError,'Stale'):
            scope.administration(value)

    def test_designer_change_is_versioned_and_journalled(self):
        self.deploy()
        previous = scope.load_active()['sha256']
        result = scope.administration(self.proposal())
        self.assertEqual(result['status'],'committed')
        self.assertFalse(result['grantsBusinessExecution'])
        self.assertEqual(scope.load_active()['policy']['version'],2)
        records = list((self.root/'scope/history').glob('*.json'))
        self.assertEqual(len(records),1)
        receipt = scope.obj(records[0].read_bytes())
        self.assertEqual(receipt['actorSid'],DESIGNER)
        self.assertEqual(receipt['before'],previous)
        self.assertEqual(receipt['after'],scope.load_active()['sha256'])

    def test_failure_before_activation_stops_until_designer_reconciliation(self):
        self.deploy()
        with patch.object(scope,'atomic_write',side_effect=OSError('synthetic write failure')):
            with self.assertRaises(OSError):
                scope.administration(self.proposal())
        with self.assertRaisesRegex(ValueError,'interrupted'):
            scope.load_active()
        result = scope.administration(recover=True)
        self.assertEqual(result['status'],'not_applied')
        self.assertEqual(scope.load_active()['policy']['version'],1)

    def test_failure_after_activation_is_not_retried_and_can_be_reconciled(self):
        self.deploy()
        original = scope.atomic_write
        def fail_receipt(path,data):
            if path.name == 'pending.json':
                raise OSError('synthetic receipt failure')
            return original(path,data)
        with patch.object(scope,'atomic_write',side_effect=fail_receipt):
            with self.assertRaises(OSError):
                scope.administration(self.proposal())
        with self.assertRaisesRegex(ValueError,'interrupted'):
            scope.load_active()
        self.assertEqual(scope.administration(recover=True)['status'],'committed')
        self.assertEqual(scope.load_active()['policy']['version'],2)

    def test_lock_is_not_automatically_bypassed(self):
        self.deploy()
        (self.root/'scope/change.lock').touch()
        with self.assertRaisesRegex(ValueError,'lock exists'):
            scope.administration(self.proposal())

    def test_deployment_mismatch_and_malformed_enrolment_rejected(self):
        self.deploy()
        self.policy['deploymentId']='other-customer'
        (self.root/'scope/policy.json').write_bytes(scope.encode(self.policy))
        with self.assertRaisesRegex(ValueError,'different deployment'):
            scope.load_active()
        self.authority['designerSid']='I am the designer'
        (self.root/'authority.json').write_bytes(scope.encode(self.authority))
        with self.assertRaises(ValueError):
            scope.load_active()

    def test_acl_rejects_broad_writes_untrusted_owner_and_null_dacl(self):
        self.root.mkdir()
        good = {'owner':'S-1-5-32-544','nullDacl':False,'rules':[{'sid':'S-1-1-0','allow':True,'rights':131209}]}
        with patch.object(scope,'acl_description',return_value=good):
            scope.require_protected(self.root,scope.ADMINS)
        for bad in [dict(good,owner=BUSINESS),dict(good,nullDacl=True),
                    dict(good,rules=[{'sid':BUSINESS,'allow':True,'rights':2}])]:
            with patch.object(scope,'acl_description',return_value=bad):
                with self.assertRaises(ValueError):
                    scope.require_protected(self.root,scope.ADMINS)

    def test_environment_claims_do_not_set_identity_or_policy_path(self):
        with patch.dict('os.environ',{'HCM_DESIGNER_SID':DESIGNER,'HCM_SCOPE_POLICY':'attacker.json','USERNAME':'designer'}):
            self.assertFalse(scope.load_active()['designerEnrolled'])

    def test_acl_child_uses_only_bundled_modules_and_no_profiles(self):
        with patch.object(scope,'windows_folder',return_value=Path('C:/Windows')), patch.object(scope.subprocess,'run',return_value=Mock(stdout=b'{}')) as run:
            scope.powershell_json('@{} | ConvertTo-Json')
        args = run.call_args.args[0]
        self.assertIn('-NoProfile',args)
        decoded = base64.b64decode(args[-1]).decode('utf-16le')
        self.assertIn("$env:PSModulePath=[IO.Path]::Combine($PSHOME,'Modules')",decoded)

    def test_acl_probe_failure_blocks_without_role_fallback(self):
        with patch.object(scope,'windows_folder',return_value=Path('C:/Windows')), patch.object(scope.subprocess,'run',side_effect=subprocess.TimeoutExpired('synthetic',1)):
            with self.assertRaisesRegex(ValueError,'operation blocked'):
                scope.powershell_json('ignored')


class ScopeGateTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.ReadinessTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root

    def test_missing_or_non_hcm_scope_blocks_export(self):
        for domain in (None,'fusion_procurement','fusion_finance','fusion_supply_chain'):
            with self.subTest(domain=domain):
                if domain is None:
                    self.fixture.manifest.pop('scope',None)
                else:
                    self.fixture.manifest['scope']={'domain':domain,'purpose':'agent_authoring',
                        'policySha256':scope.sha(scope.BASELINE.read_bytes()),'evidence':['requirements.md']}
                self.fixture.save()
                result = fixtures.gate.export(self.root,self.root/'handoff/instruction.md')
                self.assertFalse(result['ready'])
                self.assertFalse((self.root/'handoff/instruction.md').exists())

    def test_scope_change_invalidates_prior_instruction_approval(self):
        self.fixture.manifest['scope']['purpose']='framework_support'
        self.fixture.save()
        self.assertEqual(fixtures.gate.assess(self.root,'review')['marker'],'INSTRUCTION_READY_FOR_REVIEW')
        self.assertFalse(fixtures.gate.assess(self.root)['ready'])

    def test_policy_fingerprint_and_unreviewed_evidence_cannot_be_substituted(self):
        original = copy.deepcopy(self.fixture.manifest)
        self.fixture.manifest['scope']['policySha256']='0'*64
        self.fixture.save()
        self.assertFalse(fixtures.gate.assess(self.root)['ready'])
        self.fixture.manifest=original
        self.fixture.manifest['scope']['evidence']=['check.md']
        self.fixture.save()
        self.assertFalse(fixtures.gate.assess(self.root)['ready'])

    def test_builder_connected_discovery_and_changes_stop_at_scope(self):
        studio = self.root/'studio'
        studio.mkdir()
        self.fixture.manifest['scope']['domain']='fusion_procurement'
        self.fixture.save()
        for command in (['get-workflows'],['list-business-objects'],['describe-function'],['do-save-workflow'],['run-workflow-test']):
            with self.subTest(command=command):
                result=builder_controls.check(command,studio)
                self.assertFalse(result['ok'])
                self.assertEqual(result['errorCode'],'SCOPE_POLICY_BLOCKED')
        self.assertTrue(builder_controls.check(['do-save-workflow','--help'],studio)['ok'])

    def test_fscr_pre_handoff_discovery_obeys_scope(self):
        self.fixture.manifest['scope']['domain']='fusion_finance'
        self.fixture.save()
        with self.assertRaisesRegex(ValueError,'Outside approved'):
            builder_controls.check_fscr_stage(self.root)


if __name__ == '__main__':
    unittest.main()
