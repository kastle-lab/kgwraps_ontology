"""Execute mapping and validation. No modifications to the ontology or shapes."""
import argparse, hashlib, json
from pathlib import Path
from collections import Counter
from rdflib import Graph, RDF, RDFS, Namespace, Literal, URIRef, XSD
from pyshacl import validate
from rdflib.namespace import OWL
from rdflib.collection import Collection

P = Namespace("https://kastle-lab.org/polymodo/lod/ontology#")
CR = Namespace("urn:cript:field:")
SH = Namespace("http://www.w3.org/ns/shacl#")
BASE = Path(__file__).resolve().parent
ALIASES = {"processes":"process", "ingredients":"ingredient", "products":"product",
           "collections":"collection", "experiments":"experiment","properties":"property"}

def stage(obj, source):
    """Loss-minimizing local staging RDF; CR is not an official CRIPT namespace."""
    g = Graph()
    g.bind("cr",CR)
    def walk(d, path):
        uid = d.get("uid")
        key = str(uid) if isinstance(uid,str) and uid else path
        n = URIRef("urn:polymodo:cript:"+hashlib.sha256((source+"|"+key).encode()).hexdigest())
        kinds = d.get("node",[])
        if isinstance(kinds,str): kinds=[kinds]
        for t in kinds:
            if isinstance(t,str): g.add((n,RDF.type,CR[t]))
        for k,v in d.items():
            if k == "node": continue
            k = ALIASES.get(k,k)
            for i,x in enumerate(v if isinstance(v,list) else [v]):
                if x is None: continue
                if isinstance(x,dict): o=walk(x,f"{path}/{k}/{i}")
                elif isinstance(x,(str,int,float,bool)): o=Literal(x)
                else: continue
                g.add((n,CR[k],o))
        return n
    if isinstance(obj,list):
        for i,d in enumerate(obj): walk(d,f"/{i}")
    else: walk(obj,"/")
    return g

def select_excerpt(obj, source):
    """Select only the pilot's named experiments/processes. Returns input unchanged for a prepared excerpt.
    This deliberately does not generalize PhysicalProcess to all CRIPT Process nodes."""
    names = {
        "calabrese": {"Composition Analysis":{"Lyophilization"},"SCA Preparation":{"SCA wet blend toluene","SCA dry blend","SCA dry blend low cement"}},
        "cao": {"Methacrylation":{"WPI Methacrylation"}}
    }[source]
    import copy
    obj=copy.deepcopy(obj)
    for c in obj.get("collection",[]):
        c["experiment"]=[e for e in c.get("experiment",[]) if e.get("name") in names]
        for e in c["experiment"]:
            for k in ("process","processes"):
                if k in e: e[k]=[p for p in e[k] if p.get("name") in names[e["name"]]]
    return obj

def counts(g):
    return {"triples": len(g), "classes":dict(sorted(Counter(str(o).rsplit('#',1)[-1] for s,o in g.subject_objects(RDF.type)).items())),
            "predicates":dict(sorted(Counter(str(p).rsplit('#',1)[-1] for s,p,o in g).items()))}

def coverage(g,sh,ont):
    """Counts of nonempty explicit class/subject targets; subclass checks included."""
    classes=set(g.objects(None,RDF.type))
    closure={c: {c,*ont.transitive_objects(c,RDFS.subClassOf)} for c in classes}
    typed=Counter(t for _,c in g.subject_objects(RDF.type) for t in closure.get(c,{c}))
    preds=set(g.predicates())
    ct={(s,c) for s,c in sh.subject_objects(SH.targetClass)}
    pt={(s,p) for s,p in sh.subject_objects(SH.targetSubjectsOf)}
    return {"class_target_pairs_matched":sum(bool(typed[c]) for s,c in ct),
            "class_target_pairs_total":len(ct),
            "subject_predicate_target_pairs_matched":sum(p in preds for s,p in pt),
            "subject_predicate_target_pairs_total":len(pt)}
def check(name,g,sh,ont,out,mode):
    # Use the actual schema for subclass checks. Supplying it does not materialize domain/range
    # entailments when inference='none'; RDFS pass is recorded separately.
    conforms, rep, msg = validate(g,shacl_graph=sh,ont_graph=ont,inference=mode,advanced=True)
    rep.serialize(out/f"{name}-{mode}-report.ttl",format="turtle")
    (out/f"{name}-{mode}-report.txt").write_text(msg)
    print(name,mode,conforms,flush=True)
    return {"conforms":bool(conforms),"results":len(set(rep.subjects(RDF.type,SH.ValidationResult)))}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--schema",type=Path,required=True)
    ap.add_argument("--sources",type=Path,required=True)
    ap.add_argument("--out",type=Path,default=BASE/"results")
    args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    ont=Graph().parse(args.schema/"polymodo.owl",format="turtle")
    sh=Graph().parse(args.schema/"shacl-shapes.ttl",format="turtle")
    summary={}
    union=Graph()
    raw=Graph()
    for name in ("biodegradation","literature","homopolymer"):
        raw.parse(args.sources/f"{name}.nt",format="nt")
    result=raw.query((BASE/"queries/polyinfo.rq").read_text()).graph
    def evaluate(name, source, mapped, export=True):
        summary[name]={"source_triples":len(source),**counts(mapped),"coverage":coverage(mapped,sh,ont)}
        if export: mapped.serialize(args.out/f"{name}.ttl",format="turtle")
        for mode in ("none","rdfs"):
            summary[name][mode]=check(name,mapped,sh,ont,args.out,mode)
        for t in mapped: union.add(t)
    evaluate("polyinfo",raw,result)
    for name in ("calabrese","cao"):
        f=args.sources/f"{name}-excerpt.json"
        if not f.exists(): continue
        source=stage(select_excerpt(json.loads(f.read_text()),name),name)
        result=source.query((BASE/"queries/cript.rq").read_text()).graph
        evaluate("cript-"+name,source,result)
    pm=args.sources/"polymat-excerpt.ttl"
    if pm.exists():
        source=Graph().parse(pm,format="turtle")
        result=source.query((BASE/"queries/polymat.rq").read_text()).graph
        evaluate("polymat",source,result)
    summary["combined"]={**counts(union),"coverage":coverage(union,sh,ont)}
    union.serialize(args.out/"combined.ttl",format="turtle")
    cq_graph=Graph()
    for t in union: cq_graph.add(t)
    for t in ont: cq_graph.add(t)
    cq_counts={q.name:len(list(cq_graph.query(q.read_text()))) for q in sorted((BASE/"queries").glob("cq-*.rq"))}
    (args.out/"cq-smoke-counts.json").write_text(json.dumps(cq_counts,indent=2))
    for mode in ("none","rdfs"):
        summary["combined"][mode]=check("combined",union,sh,ont,args.out,mode)
    # negative control: wrong DOI datatype on otherwise valid Reference
    neg=Graph()
    n=URIRef("urn:polymodo:negative-control")
    neg.add((n,RDF.type,P.Reference))
    neg.add((n,P.hasDOI,Literal("not typed as xsd:anyURI",datatype=XSD.string)))
    summary["negative_control"]=check("negative-control",neg,sh,ont,args.out,"none")
    # Hypothetical fix only: clone the OWL and SHACL graphs in memory, then widen the
    # parent domain to include Experiment. Original files and original reports untouched.
    if pm.exists():
        proposed_ont=Graph(); proposed_sh=Graph()
        for triple in ont: proposed_ont.add(triple)
        for triple in sh: proposed_sh.add(triple)
        dom=proposed_ont.value(P.hasProperty,RDFS.domain)
        head=proposed_ont.value(dom,OWL.unionOf)
        Collection(proposed_ont,head).append(P.Experiment)
        shape=URIRef("https://kastle-lab.org/polymodo/shapes#hasPropertyDomainShape")
        head=proposed_sh.value(shape,SH["or"])
        from rdflib import BNode
        member=BNode(); proposed_sh.add((member,SH["class"],P.Experiment))
        Collection(proposed_sh,head).append(member)
        summary["hypothetical_widened_domain"]=check("combined-hypothetical-domain",union,proposed_sh,proposed_ont,args.out,"rdfs")
    (args.out/"summary.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
if __name__ == "__main__": main()
