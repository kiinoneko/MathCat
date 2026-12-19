"""Closed data routes between native jobs. No expressions or arbitrary field paths."""
from copy import deepcopy
from graphlib import TopologicalSorter

ROUTES = {
    "plot": ({"terrain","attributes","evolution"},"visualization"),
    "capacity": ({"network"},"decision"),
    "choices": ({"attributes"},"decision"),
    **{k:({"uncertainty"},"decision") for k in ("mean","low","high")}
}


def schedule(steps):
    graph, parents = TopologicalSorter(), {}
    for k in sorted(steps):
        step = steps[k]
        deps = set(step.get("after",[]))
        if "when" in step:
            key = step["when"]["from"]
            if steps.get(key,{}).get("function") != "decision":
                raise ValueError("conditional requires decision feasibility")
            deps.add(key)
        targets = set()
        for link in step.get("transfers",[]):
            source, port = link["from"], link["port"]
            allowed, target = ROUTES[port]
            if steps.get(source,{}).get("function") not in allowed or step["function"] != target:
                raise ValueError("unsupported typed transfer")
            dest = ("rhs",link["constraint"]) if "constraint" in link else (port,)
            if dest in targets:
                raise ValueError("duplicate destination")
            targets.add(dest)
            deps.add(source)
        if deps - steps.keys():
            raise ValueError("missing dependency")
        parents[k] = sorted(deps)
        graph.add(k,*parents[k])
    return list(graph.static_order()),parents


def insert(obj, field, value):
    if not isinstance(obj,dict) or field in obj:
        raise ValueError("transfer requires an empty destination")
    obj[field] = deepcopy(value)


def transfer(data, link, parent):
    r, port = parent["result"],link["port"]
    if port == "plot":
        kind = "attributes" if data["target"]=="overlay" else data["target"]
        if kind != parent["function"]:
            raise ValueError("plot target mismatch")
        insert(data,"data",r)
    elif port == "capacity":
        insert(data["allocation"],"network",dict(r["metadata"],frames=[x["input"] for x in r["frames"]]))
    elif port == "choices":
        if r["kind"] != "single":
            raise ValueError("single attribute snapshot required")
        matrix = r["analysis"]["matrix"]
        axes = [(v["id"],v["unit"]) for v in data["model"]["variables"]]
        if axes != list(zip(matrix["numeric"],matrix["units"],strict=True)):
            raise ValueError("numeric axes or units differ")
        insert(data["model"],"choices",[
            dict(id=k,values=values,source=parent["result_sha256"])
            for k,values in zip(matrix["ids"],matrix["raw"],strict=True)])
    else:
        rows = [x for x in data["model"]["constraints"] if x["id"] == link["constraint"]]
        if len(rows) != 1 or rows[0]["unit"] != r["evidence"]["unit"]:
            raise ValueError("unknown constraint or incompatible source unit")
        est = r["estimate"]
        if est["method"] != "normal":
            raise ValueError("normal recorded-value mean required")
        value = est["point"] if port=="mean" else est["confidence_interval"]["bounds"][int(port=="high")]
        insert(rows[0],"rhs",value)
