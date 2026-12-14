"""Independent, non-executing artifact checks before aistudio validation/save."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import subprocess

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON property: " + key)
        result[key] = value
    return result

REGISTRY = Path(__file__).with_name("node-contracts.json")
SCOPES = {"JOB", "CONVERSATION", "APP_SESSION", "APP_INSTANCE"}
TOKEN = re.compile(r"\{([A-Za-z_]\w*)\}")
VARIABLE = re.compile(r"\$context\.\$variables\.([A-Za-z_]\w*)")
OUTPUT = re.compile(r"\$context\.\$nodes\.((?:[A-Za-z_]\w*\.)+)\$output(?:\.([A-Za-z_]\w*))?")


def _assess(path, *, node_runtime=None):
    path = Path(path).resolve()
    issues, warnings, coverage, code_bodies = [], [], set(), []
    def fail(rule, message, where="", code=None):
        issues.append({"rule": rule, "message": message, "location": where, "nodeCode": code})
    def text(v):
        return isinstance(v, str) and bool(v.strip())
    def obj(value, where):
        if isinstance(value, str):
            try: value = json.loads(value, object_pairs_hook=unique_object)
            except (ValueError, TypeError): value = None
        if not isinstance(value, dict):
            fail("json-contract", "Expected a JSON object.", where)
            return {}
        return value
    def schema(value, where):
        result = obj(value, where)
        declared = result.get("type")
        choices = declared if isinstance(declared, list) else [declared]
        if declared is not None and any(v not in {"object", "array", "string", "number", "integer", "boolean", "null"} for v in choices):
            fail("schema-contract", "Unsupported JSON Schema type.", where)
        return result
    try:
        source = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
        if not isinstance(source, dict): raise ValueError("Artifact must be an object")
        registry = json.loads(REGISTRY.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        rules = registry["nodes"]
        if not isinstance(rules, dict) or not rules: raise ValueError("Invalid contract registry")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {"ok": False, "errorCount": 1, "issues": [{"rule": "input", "message": str(exc)}], "coverage": [], "javascriptSyntax": "not_run"}

    def bo_contract(bo, where):
        for key in ("name", "description", "objectCode", "family", "product", "objectSource", "restResourcePath"):
            if not text(bo.get(key)): fail("bo-metadata", "Required BO field: " + key, where)
        if bo.get("objectSource") not in {"ADF_BC", "SPECTRA", "HCM_SEARCH", "NonFusionOracleSource"}:
            fail("unassessed-source", "Unassessed BO source type.", where)
        if bo.get("objectSource") == "NonFusionOracleSource" and not text(bo.get("restResourceIdentifier")):
            fail("bo-datasource", "External data-source identity is required.", where)
        props = obj(bo.get("objectProperties"), where + "/objectProperties")
        funcs = props.get("tools")
        if not isinstance(funcs, list) or not funcs:
            fail("bo-functions", "At least one function definition is required.", where); return {}
        result = {}
        for fn in funcs:
            if not isinstance(fn, dict): fail("bo-functions", "Malformed function definition.", where); continue
            name = fn.get("name")
            if not text(name) or name in result: fail("bo-function-identity", "Missing/duplicate function name.", where); continue
            result[name] = fn
            if not text(fn.get("description")) or not text(fn.get("resourcePath")) or fn.get("operationType") not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
                fail("bo-function-contract", "Function needs a description, supported method and resource path.", where + "/" + name)
            params = fn.get("parameterDefinitions", [])
            headers = fn.get("headers", {})
            header_names = list(headers) if isinstance(headers, dict) else [h.get("name") for h in headers if isinstance(h, dict)] if isinstance(headers, list) else []
            folded = [h.lower() for h in header_names if isinstance(h, str)]
            if len(set(folded)) != len(folded):
                fail("header-identity", "Header names must be unique ignoring case.", where + "/" + name)
            if fn.get("operationType") in {"POST", "PUT", "PATCH"} and any(h.lower() == "content-type" and h != "Content-Type" for h in header_names if isinstance(h, str)):
                fail("sample-content-type-case", "Use canonical Content-Type so the installed sample runner overrides its JSON default without duplicate case variants.", where + "/" + name)
            if not isinstance(params, list): fail("bo-parameters", "Parameters must be a list.", where); params=[]
            names=[p.get("name") for p in params if isinstance(p, dict)]
            if len(names)!=len(params) or any(not text(n) for n in names) or len(set(names))!=len(names):
                fail("bo-parameters", "Missing/duplicate parameter names.", where + "/" + name)
            for param in params:
                if not isinstance(param,dict):continue
                if not text(param.get("description")): fail("bo-parameter-description", "Parameter description is required.", where + "/" + name)
                if "dataType" in param and param["dataType"] not in {"boolean","date","integer","number","string"}: fail("bo-parameter-type", "Unsupported parameter type.", where + "/" + name)
            raw = str(fn.get("resourcePath", "")) + str(fn.get("bodyTemplate", ""))
            for header in fn.get("headers", []):
                if isinstance(header, dict): raw += str(header.get("value", ""))
            if set(TOKEN.findall(raw)) - set(names): fail("bo-token-definition", "Runtime placeholders lack parameter definitions.", where + "/" + name)
            examples=fn.get("sampleQueries", [])
            if not isinstance(examples,list) or not examples: fail("bo-examples", "Function examples are missing.", where + "/" + name); continue
            for example in examples:
                if not isinstance(example, dict) or not text(example.get("description")):
                    fail("bo-example-label", "Every example needs a description.", where + "/" + name); continue
                value=example.get("query")
                if value is None or (isinstance(value,str) and not value.strip()): fail("bo-example-payload", "Blank example payload.", where + "/" + name)
                elif isinstance(value,str):
                    try: json.loads(value)
                    except ValueError: fail("bo-example-payload", "Example payload must be JSON.", where + "/" + name)
        return result

    if path.suffix.lower() == ".bo":
        bo_contract(source, str(path))
        coverage.add("BO")
    elif path.suffix.lower() == ".wf":
        if not text(source.get("workflowCode")): fail("workflow-identity", "workflowCode is required.")
        spec = obj(source.get("specification"), "/specification")
        ids, nodes, pipelines, contexts = {}, {}, [], []
        display_names = {}
        def visit(pipe, where, inherited, prefix=""):
            if not isinstance(pipe,dict): fail("pipeline", "Missing pipeline object.", where); return
            variables=pipe.get("variables", [])
            if not isinstance(variables,list): fail("variables", "Variable declarations must be a list.", where); variables=[]
            names=set(inherited); local_names=set()
            for v in variables:
                if not isinstance(v,dict) or not text(v.get("name")):
                    fail("variables", "Variable name is required.", where); continue
                name=v["name"]
                if name in local_names: fail("variables", "Duplicate variable declaration: " + name, where)
                local_names.add(name); names.add(name)
                if not text(v.get("id")) or v.get("scope") not in SCOPES or not text(v.get("type")):
                    fail("variable-contract", "Variable needs id, type and supported scope.", where + "/" + name)
                if v.get("type") in {"object", "array"}:
                    ts=obj(v.get("typeSpecification"), where + "/" + name)
                    if ts.get("type")!=v["type"]: fail("variable-schema", "Variable schema/type mismatch.", where + "/" + name)
                if "defaultValue" in v: fail("variable-default", "Initialize variables through SET_FIELDS, not defaultValue.", where + "/" + name)
            rows=pipe.get("pipelineNodes")
            if not isinstance(rows,list) or not rows: fail("pipeline", "Nonempty pipelineNodes is required.", where); return
            local_ids=set(); local_codes=set(); pipelines.append((pipe,where,local_ids))
            for n in rows:
                if not isinstance(n,dict): fail("node", "Node must be an object.", where); continue
                nid=n.get("id"); code=n.get("code"); kind=n.get("type")
                if not text(nid) or not text(code): fail("node-identity", "Node needs string id/code.", where); continue
                if nid in ids: fail("duplicate-id", "Node ID is not unique: " + nid, where, code)
                if code in local_codes: fail("duplicate-code", "Node code is not unique in this pipeline.", where, code)
                local_ids.add(nid); local_codes.add(code); ids[nid]=n; full=prefix+code; nodes[full]=n
                if kind not in rules: fail("unassessed-node", "Node type is not assessed by this contract version: " + str(kind),where,code); continue
                coverage.add(kind); rule=rules[kind]; loc=where+"/"+code
                meta=n.get("metadata",{})
                if not isinstance(meta,dict): fail("node-metadata", "Metadata must be an object.",loc,code); meta={}
                display_name = meta.get("name")
                if kind not in {"START", "END", "ADD"} and text(display_name):
                    name_key = display_name.strip().casefold()
                    if name_key in display_names:
                        fail("duplicate-node-name", "Node display name is not unique across the workflow: " + display_name + "; first used at " + display_names[name_key], loc + "/metadata/name", code)
                    else:
                        display_names[name_key] = loc
                inputs=n.get("inputs",[])
                if not isinstance(inputs,list): fail("node-inputs", "Inputs must be a list.",loc,code); inputs=[]
                ins={}
                for row in inputs:
                    if not isinstance(row,dict) or not text(row.get("name")): fail("node-inputs", "Input name is missing.",loc,code); continue
                    if row["name"] in ins: fail("duplicate-input", "Duplicate input: "+row["name"],loc,code)
                    ins[row["name"]]=row
                for key in rule.get("inputs",[]):
                    if key not in ins or ins[key].get("type")!="string" or not text(ins[key].get("value")) or ins[key].get("value","").strip() in {"{{}}","{{ }}"}:
                        fail("required-input", "Required nonempty string input: "+key,loc,code)
                if "onlyInputs" in rule and set(ins)-set(rule["onlyInputs"]): fail("wrong-node-input", "Inputs belong to another node contract: "+", ".join(sorted(set(ins)-set(rule["onlyInputs"]))),loc,code)
                for key in rule.get("metadata",[]):
                    if not text(meta.get(key)): fail("required-metadata", "Required metadata: "+key,loc,code)
                if kind == "TOOL" and meta.get("toolCode") != "ORA_USER_SESSION_TOOL":
                    fail("unassessed-variant", "Only the built-in user-session TOOL contract is assessed in this version.", loc, code)
                outcomes=n.get("outcomes",{})
                if not isinstance(outcomes,dict): fail("outcomes", "Outcomes must be an object.",loc,code); outcomes={}
                if rule.get("terminal") and outcomes: fail("terminal-edge", "Terminal node has outgoing edges.",loc,code)
                if kind=="RETURN" and meta.get("errorNodeId"): fail("terminal-error-handler", "RETURN cannot have an error handler.",loc,code)
                for key in rule.get("outcomes",[]):
                    if not text(outcomes.get(key)): fail("required-outcome", "Required outcome: "+key,loc,code)
                if rule.get("nonemptyOutcomes") and not outcomes: fail("outcomes", "At least one explicit case is required.",loc,code)
                if kind=="CONDITION" and set(outcomes)!={"true","false"}: fail("condition-outcomes", "CONDITION requires true/false only.",loc,code)
                if kind in {"EMAIL","LLM","BO_FUNCTION","CODE"} and "failure" in outcomes: fail("failure-outcome", "Use metadata.errorNodeId rather than an invented failure outcome.",loc,code)
                if rule.get("convergence") and not text(n.get("convergenceTargetId")): fail("convergence", "Branch convergence target is required.",loc,code)
                if kind=="SET_FIELDS":
                    if not ins: fail("assignments", "At least one variable assignment is required.",loc,code)
                    for name in ins:
                        if name not in names: fail("undefined-variable", "SET_FIELDS writes undeclared variable: "+name,loc,code)
                parsed_schema=None
                if text(n.get("outputSpecification")): parsed_schema=schema(n["outputSpecification"],loc+"/outputSpecification")
                if kind=="CODE":
                    if meta.get("sourceType")=="reusableFunctions": fail("unassessed-variant", "Reusable CODE requires its dedicated contract assessment.",loc,code)
                    elif text(meta.get("sourceCode")): code_bodies.append({"code":full,"source":meta["sourceCode"]})
                    if meta.get("returnType") not in {"array","boolean","number","object","string"}: fail("code-return-type", "Unsupported/missing CODE returnType.",loc,code)
                    if not parsed_schema or parsed_schema.get("type")!="object" or set(parsed_schema.get("properties",{}))!={"result","timeout","error"}: fail("code-output-wrapper", "CODE requires its fixed result/timeout/error schema.",loc,code)
                if kind=="LOOP" and meta.get("loopType") not in {"SEQUENTIAL","PARALLEL"}: fail("loop-type", "LOOP must specify supported loopType.",loc,code)
                if rule.get("container"):
                    body=meta.get("dataPipeline"); children=body.get("pipelineNodes",[]) if isinstance(body,dict) else []
                    expected_start="start_"+nid; expected_end="end_"+nid
                    if not isinstance(body,dict) or body.get("rootNode")!=expected_start or not isinstance(children,list) or not any(isinstance(x,dict) and x.get("id")==expected_start and x.get("type")=="START" for x in children) or not any(isinstance(x,dict) and x.get("id")==expected_end and x.get("type")=="END" for x in children):
                        fail("container-contract", "Container requires matching scoped START/END and root.",loc,code)
                    if kind=="WHILE":
                        condition=ins.get("condition",{}).get("value","")
                        watched=set(VARIABLE.findall(condition)) if isinstance(condition,str) else set()
                        def writes(rows):
                            found=set()
                            for item in rows if isinstance(rows,list) else []:
                                if not isinstance(item,dict):continue
                                if item.get("type")=="SET_FIELDS":
                                    found.update(i.get("name") for i in item.get("inputs",[]) if isinstance(i,dict))
                                found.update(writes(item.get("metadata",{}).get("dataPipeline",{}).get("pipelineNodes",[])))
                            return found
                        if watched-writes(children):fail("loop-state-update", "WHILE state has no declared body writer: "+", ".join(sorted(watched-writes(children))),loc,code)
                    visit(body,loc+"/dataPipeline",names,full+".")
                contexts.append((n,loc,names,prefix,local_ids))
        visit(spec.get("dataPipeline"),"/specification/dataPipeline",set())
        for pipe,loc,local_ids in pipelines:
            if pipe.get("rootNode") not in local_ids: fail("pipeline-root", "Pipeline root does not resolve in its own scope.",loc)
        bo_index={}
        for ancestor in path.parents:
            if ancestor.name=="workflows":
                folder=ancestor.parent/"businessObjects"
                if folder.exists():
                    for bf in folder.rglob("*.bo"):
                        try:
                            bo=json.loads(bf.read_text(encoding="utf-8-sig")); key=bo.get("objectCode")
                            if key in bo_index: fail("bo-identity", "Ambiguous local BO identity: "+str(key))
                            bo_index[key]=(bo,str(bf))
                        except (OSError,ValueError,AttributeError): fail("bo-source", "Referenced-module BO file is malformed: "+bf.name)
                break
        for n,loc,names,prefix,local_ids in contexts:
            code=n["code"];meta=n.get("metadata",{})
            if not isinstance(meta,dict):continue
            for target in (n.get("outcomes",{}) or {}).values():
                if target not in local_ids: fail("edge-target", "Outcome does not resolve in its pipeline scope.",loc,code)
            if meta.get("errorNodeId") and meta["errorNodeId"] not in ids: fail("error-target", "Error handler target is missing.",loc,code)
            if n.get("type") in {"SWITCH","CONDITION"} and n.get("convergenceTargetId") not in local_ids: fail("convergence", "Convergence target does not resolve in this pipeline.",loc,code)
            raw=json.dumps({"inputs":n.get("inputs"),"sourceCode":meta.get("sourceCode")})
            for var in set(VARIABLE.findall(raw)):
                if var not in names: fail("undefined-variable", "Reads undeclared variable: "+var,loc,code)
            for match in OUTPUT.finditer(raw):
                target=match.group(1).rstrip("."); producer=nodes.get(target) or nodes.get(prefix+target)
                if not producer: fail("output-reference", "Output producer does not resolve: "+target,loc,code); continue
                field=match.group(2)
                if field:
                    try: ps=json.loads(producer.get("outputSpecification","{}"))
                    except (ValueError,TypeError): ps={}
                    if field not in ps.get("properties",{}): fail("output-field", "Referenced top-level output field is not declared: "+target+"."+field,loc,code)
            if n.get("type")=="BO_FUNCTION":
                key=meta.get("businessObjectCode"); entry=bo_index.get(key)
                if not entry:
                    warnings.append({"rule":"external-bo", "nodeCode":code,"message":"No local BO contract; native discovery remains responsible for external identity/function/schema verification."});continue
                bo,where=entry;funcs=bo.get("objectProperties",{}).get("tools",[]);match=[f for f in funcs if isinstance(f,dict) and f.get("name")==meta.get("functionName")]
                if len(match)!=1:fail("bo-binding","Local BO function is missing/ambiguous.",loc,code);continue
                fn=match[0];tokens=set(TOKEN.findall(str(fn.get("resourcePath",""))+str(fn.get("bodyTemplate",""))))
                for header in fn.get("headers",[]):
                    if isinstance(header,dict):tokens.update(TOKEN.findall(str(header.get("value",""))))
                actual={x.get("name") for x in n.get("inputs",[]) if isinstance(x,dict)}
                if actual!=tokens:fail("bo-input-binding","BO inputs differ from actual runtime placeholders.",loc,code)
        # Reachability is structural only; it does not prove branch feasibility.
        graph={k:[] for k in ids}
        for n in ids.values():
            if isinstance(n.get("outcomes"),dict):graph[n["id"]].extend(n["outcomes"].values())
            meta=n.get("metadata",{})
            if isinstance(meta,dict):
                if meta.get("errorNodeId"):graph[n["id"]].append(meta["errorNodeId"])
                if isinstance(meta.get("dataPipeline"),dict):graph[n["id"]].append(meta["dataPipeline"].get("rootNode"))
            if n.get("convergenceTargetId"):graph[n["id"]].append(n["convergenceTargetId"])
        seen=set();todo=[spec.get("dataPipeline",{}).get("rootNode")]
        while todo:
            nid=todo.pop()
            if nid in seen or nid not in graph:continue
            seen.add(nid);todo.extend(graph[nid])
        for nid,n in ids.items():
            if nid not in seen:fail("unreachable-node","Node is disconnected from root/error/container paths.",code=n["code"])
        visiting, finished = set(), set()
        def cycle(nid):
            if nid in visiting: return True
            if nid in finished or nid not in graph: return False
            visiting.add(nid)
            found=any(cycle(target) for target in graph[nid])
            visiting.remove(nid);finished.add(nid)
            return found
        if any(cycle(nid) for nid in graph if nid not in finished):
            fail("unassessed-cycle", "Explicit graph cycle needs an assessed loop/retry contract; engine-owned WHILE/LOOP repetition is separate.")
    else:
        fail("artifact-type","Only .wf and .bo contracts are assessed.")
    syntax="not_run"
    if node_runtime and code_bodies and not issues:
        script="const fs=require('fs');for(const x of JSON.parse(fs.readFileSync(0,'utf8'))){try{new Function('$context',x.source)}catch(e){process.stderr.write(x.code+': '+e.message);process.exit(2)}}"
        try:
            result=subprocess.run([str(node_runtime),"-e",script],input=json.dumps(code_bodies),capture_output=True,text=True,encoding="utf-8",timeout=10)
            syntax="pass" if result.returncode==0 else "fail"
            if result.returncode:fail("javascript-syntax",result.stderr[:1000])
        except (OSError,subprocess.TimeoutExpired) as exc:syntax="blocked";fail("javascript-syntax",str(exc))
    return {"ok":not issues,"policyVersion":registry.get("version"),"errorCount":len(issues),"issues":issues,"warnings":warnings,"coverage":sorted(coverage),"javascriptSyntax":syntax,"limit":"Static contracts and optional compilation only; not semantic, permission, schema truth, branch feasibility, remote build or runtime proof."}


def assess(path, *, node_runtime=None):
    """Return a controlled failure for malformed artifacts/registries as well."""
    try:
        return _assess(path, node_runtime=node_runtime)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError) as exc:
        return {"ok": False, "errorCount": 1,
                "issues": [{"rule": "malformed-contract", "message": str(exc)}],
                "coverage": [], "javascriptSyntax": "not_run"}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file",type=Path,required=True)
    parser.add_argument("--node-runtime")
    args=parser.parse_args()
    try:result=assess(args.file,node_runtime=args.node_runtime)
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as exc:
        result={"ok":False,"errorCount":1,"issues":[{"rule":"malformed-contract","message":str(exc)}]}
    print(json.dumps(result,indent=2))
    return 0 if result["ok"] else 2

if __name__=="__main__":raise SystemExit(main())
