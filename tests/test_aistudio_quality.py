"""Offline regressions for independent aistudio structural contracts and dispatch."""
import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock
from native_stub import NativeProcess

ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
Q=load("artifact_quality",ROOT/"integrations/aistudio/quality.py")
L=load("quality_launcher",ROOT/"integrations/aistudio/run.py")

def wrapper():return json.dumps({"type":"object","properties":{"result":{"type":"object"},"timeout":{"type":"boolean"},"error":{"type":"string"}},"required":["result","timeout","error"]})
def node(code,kind,out=None,inputs=None,metadata=None):
    return {"id":code,"code":code,"type":kind,"outcomes":out or {},"inputs":[{"name":k,"type":"string","value":v} for k,v in (inputs or {}).items()],"metadata":metadata or {}}
def code(code,out):
    n=node(code,"CODE",out,metadata={"sourceCode":"return {active:false};","returnType":"object"});n["outputSpecification"]=wrapper();return n

def valid():
    body=[node("start_BATCH","START",{"success":"BODY"}),code("BODY",{"success":"WRITE_BODY"}),node("WRITE_BODY","SET_FIELDS",{"success":"end_BATCH"},{"scan":"{{$context.$nodes.BATCH.BODY.$output.result}}"}),node("end_BATCH","END")]
    loop=node("BATCH","WHILE",{"success":"STOP"},{"condition":"{{$context.$variables.scan.active === true}}"},{"dataPipeline":{"rootNode":"start_BATCH","pipelineNodes":body}})
    rows=[node("START","START",{"success":"INIT"}),code("INIT",{"success":"SET_INITIAL"}),node("SET_INITIAL","SET_FIELDS",{"success":"BATCH"},{"scan":"{{$context.$nodes.INIT.$output.result}}"}),loop,node("STOP","RETURN",inputs={"returnValue":"Synthetic stop"})]
    return {"workflowCode":"SYNTHETIC_QUALITY_CASE","specification":{"dataPipeline":{"rootNode":"START","pipelineNodes":rows,"variables":[{"id":"scan","name":"scan","type":"object","scope":"JOB","typeSpecification":json.dumps({"type":"object","properties":{"active":{"type":"boolean"}}})}]}}}

class QualityTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.path=self.root/"src/workflows/case.wf";self.path.parent.mkdir(parents=True);self.doc=valid()
    def write(self):self.path.write_text(json.dumps(self.doc),encoding="utf-8");return self.path
    def report(self):return Q.assess(self.write())
    def error(self,rule):
        r=self.report();self.assertFalse(r["ok"],r);self.assertIn(rule,[x["rule"] for x in r["issues"]])
    def find(self,name):
        def walk(rows):
            for n in rows:
                yield n
                yield from walk(n.get("metadata",{}).get("dataPipeline",{}).get("pipelineNodes",[]))
        return next(n for n in walk(self.doc["specification"]["dataPipeline"]["pipelineNodes"]) if n["code"]==name)
    def insert(self,n):
        self.find("BATCH")["outcomes"]["success"]=n["id"]
        self.doc["specification"]["dataPipeline"]["pipelineNodes"].append(n)
    def bo(self):
        p=self.root/"src/businessObjects/source.bo";p.parent.mkdir(parents=True,exist_ok=True)
        doc={"name":"Synthetic Reader","description":"Synthetic contract only","objectCode":"SYNTHETIC_READER","family":"HCM","product":"ABSENCES","objectSource":"ADF_BC","restResourcePath":"/synthetic","objectProperties":{"tools":[{"name":"Read","description":"Read a synthetic page","operationType":"GET","resourcePath":"/synthetic?offset={offset}","parameterDefinitions":[{"id":1,"name":"offset","description":"Page offset","dataType":"integer","isToken":True}],"sampleQueries":[{"description":"SYNTHETIC illustrative shape","query":{"items":[]}}]}]}}
        p.write_text(json.dumps(doc),encoding="utf-8");return p,doc
    def test_valid_scoped_loop_passes_without_execution(self):self.assertTrue(self.report()["ok"])
    def test_duplicate_display_names_with_distinct_codes_are_rejected(self):
        self.find("INIT")["metadata"]["name"]="Read Failed"
        self.find("STOP")["metadata"]["name"]="Read Failed"
        self.error("duplicate-node-name")
    def test_duplicate_display_names_across_nested_scopes_are_rejected(self):
        self.find("INIT")["metadata"]["name"]="Read Failed"
        self.find("BODY")["metadata"]["name"]="Read Failed"
        self.error("duplicate-node-name")
    def test_display_names_are_compared_trimmed_and_casefolded(self):
        self.find("INIT")["metadata"]["name"]="Read Failed"
        self.find("BODY")["metadata"]["name"]=" read failed "
        self.error("duplicate-node-name")
    def test_distinct_display_names_preserve_the_valid_graph(self):
        self.find("INIT")["metadata"]["name"]="Initialize retrieval"
        self.find("BODY")["metadata"]["name"]="Collect retrieval page"
        self.assertTrue(self.report()["ok"])
    def test_structural_start_end_labels_can_repeat(self):
        def walk(value):
            if isinstance(value,dict):
                if value.get("type")in {"START","END"}:value.setdefault("metadata",{})["name"]="Boundary"
                for child in value.values():walk(child)
            elif isinstance(value,list):
                for child in value:walk(child)
        walk(self.doc)
        self.assertTrue(self.report()["ok"])
    def test_user_session_tool_contract_passes(self):
        self.insert(node("SESSION", "TOOL", {"success":"STOP"}, metadata={"toolCode":"ORA_USER_SESSION_TOOL"}))
        self.assertTrue(self.report()["ok"])
    def test_other_tool_variants_remain_unassessed(self):
        self.insert(node("SESSION", "TOOL", {"success":"STOP"}, metadata={"toolCode":"UNASSESSED_TOOL"}))
        self.error("unassessed-variant")
    def test_user_session_requires_tool_identity(self):
        self.insert(node("SESSION", "TOOL", {"success":"STOP"}))
        self.error("required-metadata")
    def test_action_content_type_case_avoids_sample_default_collision(self):
        path, doc=self.bo(); fn=doc["objectProperties"]["tools"][0];fn["operationType"]="POST";fn["headers"]={"content-type":"application/vnd.oracle.adf.action+json"}
        path.write_text(json.dumps(doc),encoding="utf-8")
        self.assertIn("sample-content-type-case",[x["rule"] for x in Q.assess(path)["issues"]])
        fn["headers"]={"Content-Type":"application/vnd.oracle.adf.action+json"};path.write_text(json.dumps(doc),encoding="utf-8")
        self.assertTrue(Q.assess(path)["ok"])
    def test_duplicate_header_case_variants_are_rejected(self):
        path, doc=self.bo();doc["objectProperties"]["tools"][0]["headers"]={"X-Test":"a","x-test":"b"};path.write_text(json.dumps(doc),encoding="utf-8")
        self.assertIn("header-identity",[x["rule"] for x in Q.assess(path)["issues"]])
    def test_original_switch_inputs_on_while_are_rejected(self):
        self.find("BATCH")["inputs"]=[{"name":"caseExpression","type":"string","value":"{{$context.$variables.scan.phase}}"}]
        self.error("required-input");self.error("wrong-node-input")
    def test_blank_or_non_string_condition_is_rejected(self):
        for value in ["", "   ", None, False, "{{}}"]:
            with self.subTest(value=value):self.find("BATCH")["inputs"][0]["value"]=value;self.error("required-input")
    def test_nested_root_and_ids_are_checked(self):
        self.find("BATCH")["metadata"]["dataPipeline"]["rootNode"]="missing"
        self.error("container-contract");self.error("pipeline-root")
    def test_nested_identity_collision_is_rejected(self):
        self.find("BODY")["id"]="BATCH";self.error("duplicate-id")
    def test_loop_condition_state_must_have_body_writer(self):
        self.find("WRITE_BODY")["inputs"]=[];self.error("loop-state-update")
    def test_dangling_normal_and_error_edges_are_rejected(self):
        self.find("BODY")["outcomes"]["success"]="missing";self.error("edge-target")
        self.doc=valid();self.find("BODY")["metadata"]["errorNodeId"]="missing";self.error("error-target")
    def test_terminal_edges_are_rejected(self):
        self.find("STOP")["outcomes"]={"success":"INIT"};self.error("terminal-edge")
    def test_disconnected_node_is_rejected(self):
        self.doc["specification"]["dataPipeline"]["pipelineNodes"].append(node("FLOAT","RETURN",inputs={"returnValue":"not wired"}));self.error("unreachable-node")
    def test_unknown_node_coverage_cannot_silently_pass(self):
        self.find("BODY")["type"]="FUTURE_UNASSESSED_NODE";self.error("unassessed-node")
    def test_missing_code_output_wrapper_and_bad_type_are_rejected(self):
        del self.find("BODY")["outputSpecification"];self.error("code-output-wrapper")
        self.doc=valid();self.find("BODY")["metadata"]["returnType"]="made-up";self.error("code-return-type")
    def test_invalid_output_json_is_rejected(self):
        self.find("BODY")["outputSpecification"]="{";self.error("json-contract")
    def test_undeclared_reads_and_writes_are_rejected(self):
        self.find("BATCH")["inputs"][0]["value"]="{{$context.$variables.missing.active}}";self.error("undefined-variable")
        self.doc=valid();self.find("WRITE_BODY")["inputs"][0]["name"]="missing";self.error("undefined-variable")
    def test_variable_schema_scope_and_defaults_are_checked(self):
        var=self.doc["specification"]["dataPipeline"]["variables"][0];var["scope"]="PRIVATE";self.error("variable-contract")
        var["scope"]="JOB";var["typeSpecification"]='{"type":"array"}';self.error("variable-schema")
        var["defaultValue"]={};self.error("variable-default")
    def test_switch_join_and_condition_branches_are_checked(self):
        self.insert(node("SW","SWITCH",{"a":"STOP"},{"caseExpression":"{{true}}"}));self.error("convergence")
        self.doc=valid();self.insert(node("IF","CONDITION",{"true":"STOP"},{"condition":"{{true}}"}));self.error("required-outcome")
    def test_llm_and_email_required_inputs_are_checked(self):
        for kind,ins in [("LLM",{}),("EMAIL",{"subject":"Synthetic","body":"Synthetic"})]:
            with self.subTest(kind=kind):
                self.doc=valid();self.insert(node("ACTION",kind,{"success":"STOP"},ins));self.error("required-input")
    def test_email_has_no_invented_failure_outcome(self):
        self.insert(node("MAIL","EMAIL",{"success":"STOP","failure":"STOP"},{"toList":"nobody@example.invalid","subject":"Synthetic","body":"Never executed"}));self.error("failure-outcome")
    def test_output_references_and_declared_fields_are_checked(self):
        self.find("STOP")["inputs"][0]["value"]="{{$context.$nodes.NOT_REAL.$output.value}}";self.error("output-reference")
        self.find("STOP")["inputs"][0]["value"]="{{$context.$nodes.INIT.$output.invented}}";self.error("output-field")
    def test_local_bo_function_and_tokens_are_checked(self):
        self.bo();n=node("FETCH","BO_FUNCTION",{"success":"STOP"},{"offset":"0"},{"businessObjectCode":"SYNTHETIC_READER","functionName":"Read"});self.insert(n);self.assertTrue(self.report()["ok"])
        n["metadata"]["functionName"]="Missing";self.error("bo-binding")
        n["metadata"]["functionName"]="Read";n["inputs"]=[];self.error("bo-input-binding")
    def test_bo_standalone_examples_and_tokens_are_checked(self):
        p,doc=self.bo();self.assertTrue(Q.assess(p)["ok"])
        doc["objectProperties"]["tools"][0]["sampleQueries"]=[];p.write_text(json.dumps(doc),encoding="utf-8");self.assertFalse(Q.assess(p)["ok"])
        doc["objectProperties"]["tools"][0]["parameterDefinitions"]=[];p.write_text(json.dumps(doc),encoding="utf-8");self.assertIn("bo-token-definition",[x["rule"] for x in Q.assess(p)["issues"]])
    def test_malformed_artifacts_and_registry_fail_closed(self):
        for value in [[],None,{"specification":{"dataPipeline":None}},{"workflowCode":"X","specification":{"dataPipeline":{"pipelineNodes":[None]}}}]:
            with self.subTest(value=value):self.path.write_text(json.dumps(value),encoding="utf-8");self.assertFalse(Q.assess(self.path)["ok"])
        bad=self.root/"registry.json";bad.write_text("[]",encoding="utf-8")
        with patch.object(Q,"REGISTRY",bad):self.assertFalse(self.report()["ok"])
    def test_compiler_failure_or_unavailability_blocks_save_quality(self):
        self.write()
        with patch.object(Q.subprocess,"run",return_value=Mock(returncode=2,stderr="BODY: syntax error")):
            self.assertFalse(Q.assess(self.path,node_runtime="synthetic-node")["ok"])
        with patch.object(Q.subprocess,"run",side_effect=OSError("Compiler unavailable")):
            self.assertEqual(Q.assess(self.path,node_runtime="synthetic-node")["javascriptSyntax"],"blocked")
    def test_loop_variant_and_collection_are_assessed(self):
        n=self.find("BATCH");n["type"]="LOOP";n["inputs"]=[{"name":"collection","type":"string","value":"{{[]}}"}];n["metadata"]["loopType"]="SEQUENTIAL"
        self.assertTrue(self.report()["ok"])
        n["metadata"]["loopType"]="UNASSESSED";self.error("loop-type")
        n["metadata"]["loopType"]="SEQUENTIAL";n["inputs"]=[];self.error("required-input")
    def test_duplicate_json_properties_are_not_silently_accepted(self):
        self.path.write_text('{"workflowCode":"A","workflowCode":"B"}',encoding="utf-8")
        self.assertFalse(Q.assess(self.path)["ok"])
    def test_valid_array_schema_is_not_rejected_as_object_only(self):
        n=node("MODEL","LLM",{"success":"STOP"},{"prompt":"Synthetic list"});n["outputSpecification"]='{"type":"array","items":{"type":"string"}}';self.insert(n)
        self.assertTrue(self.report()["ok"])
    def test_launcher_artifacts_cannot_escape_selected_workspace(self):
        self.write();report=L.check_command_quality(["do-save-workflow","--file",str(self.path)],self.root/"another-workspace","unused")
        self.assertFalse(report["ok"]);self.assertEqual(report["issues"][0]["rule"],"source-boundary")
    def test_launcher_failure_occurs_before_settings_or_native_cli(self):
        self.find("BATCH")["inputs"]=[];self.write()
        registry=self.root/"registry.json";registry.write_text(json.dumps({"packages":{"fscr":{"root":str(self.root/"fscr")},"aistudio":{"root":str(self.root/"upstream"),"workspace":str(self.path.parent),"properties":str(self.root/"unused.properties")}},"runtimes":{"node":"synthetic-node"}}),encoding="utf-8")
        with patch.object(L,"prepare_workspace") as prep,patch.object(L.subprocess,"Popen") as native,contextlib.redirect_stdout(io.StringIO()) as output:
            rc=L.main(["--registry",str(registry),"--","do-save-workflow","--file",str(self.path)])
        self.assertEqual(rc,2);prep.assert_not_called();native.assert_not_called();self.assertEqual(json.loads(output.getvalue())["errorCode"],"LOCAL_ARTIFACT_QUALITY_FAILED")
    def test_unassessed_explicit_cycle_cannot_silently_pass(self):
        self.find("WRITE_BODY")["outcomes"]["success"]="BODY";self.error("unassessed-cycle")
    def test_post_save_failure_reports_possible_commit_without_retry(self):
        self.write();pkg=self.root/"upstream";script=pkg/".agents/skills/aistudio/scripts/aistudio.js";script.parent.mkdir(parents=True);script.write_text("// synthetic never executed",encoding="utf-8")
        registry=self.root/"registry.json";registry.write_text(json.dumps({"packages":{"fscr":{"root":str(self.root/"fscr")},"aistudio":{"root":str(pkg),"workspace":str(self.path.parent),"properties":str(self.root/"unused.properties")}},"runtimes":{"node":"synthetic-node"}}),encoding="utf-8")
        with patch.object(L,"prepare_workspace"),patch.object(L,"check_builder_controls",return_value={"ok":True}),patch.object(L,"check_command_quality",side_effect=[{"ok":True},{"ok":False,"issues":[{"rule":"required-input"}]}]),patch.object(L.subprocess,"Popen",return_value=NativeProcess()) as native,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()) as errors:
            rc=L.main(["--registry",str(registry),"--","do-save-workflow","--file",str(self.path)])
        self.assertEqual(rc,2);native.assert_called_once();result=json.loads(errors.getvalue().splitlines()[0]);self.assertEqual(result["errorCode"],"POST_SAVE_QUALITY_FAILED");self.assertTrue(result["remoteSaveMayHaveSucceeded"])
    def test_launcher_help_passthrough_and_file_argument_checks(self):
        self.assertIsNone(L.check_command_quality(["do-save-workflow","--help"],self.root,"unused"))
        self.assertFalse(L.check_command_quality(["do-save-workflow"],self.root,"unused")["ok"])
        self.assertFalse(L.check_command_quality(["do-save-bo","--file=a","--file=b"],self.root,"unused")["ok"])
        self.assertIsNone(L.check_command_quality(["whoami"],self.root,"unused"))

if __name__=="__main__":unittest.main()
