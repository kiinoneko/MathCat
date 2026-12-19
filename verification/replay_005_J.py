"""Verify historical catalogs in Git, then replay the four local exchanges."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess

from implementations.integration.adapter import check, pack, serve
from implementations.integration.catalog import PATH, encoded
from implementations.network.output import encode
from implementations.registry import ROOT, read
from implementations.visualization.decision import png
from implementations.visualization.export import _csv
from implementations.visualization.plots import figure
from implementations.visualization.style import style

BASE = "cbafccff4651e1abc556773df43c98288d0dc9cc"
NAMES = ("science","industry","public","transport")


def history():
    catalogs = [read(ROOT/f"verification/catalog-005-{s}.json") for s in "ABCDEFGHI"]
    commits = [c["base_sha"] for c in catalogs[1:]]+[BASE]
    counts = {}
    for key,c,sha in zip("ABCDEFGHI",catalogs,commits,strict=True):
        if len(sha)!=40 or any(d not in "0123456789abcdef" for d in sha):
            raise ValueError("invalid snapshot ID")
        def blob(path):
            return subprocess.check_output(["git","show",sha+":"+path],cwd=ROOT)
        if json.loads(blob(f"verification/catalog-005-{key}.json")) != c:
            raise ValueError("changed historical catalog "+key)
        for name,expected in c["sha256"].items():
            if sha256(blob(name)).hexdigest() != expected:
                raise ValueError("changed historical evidence "+key+" "+name)
        counts[key] = dict(sha=sha,files=len(c["sha256"]))
    return counts


def draw(doc):
    with style():
        fig = figure(doc)
        try:
            buf = BytesIO()
            fig.savefig(buf,format="png",metadata={"Software":"MathCat 005-J"})
            return buf.getvalue()
        finally:
            fig.clear()


def project(name,r):
    # Keep environment-bound evidence in the full response. Store invariant quantities separately.
    if name == "science":
        return dict(initial=r["field"]["space"]["points"]["probe"]["value"],
                    samples=[dict(time=s["time"],z=s["z"],potential=s["potential"])
                             for s in r["motion"]["samples"]])
    if name == "industry":
        return dict(estimate=r["sample"]["estimate"],ids=r["features"]["analysis"]["matrix"]["ids"],
                    nominal=r["nominal"]["solution"],conservative=r["conservative"]["solution"])
    if name == "public":
        return dict(baseline=r["portfolio"]["solution"],comparison=r["portfolio"]["scenarios"])
    return dict(shortest=r["routes"]["frames"][0]["structure"]["cost"]["s"],
                allocation=r["dispatch"]["solution"])


def trial(name):
    request = pack(**read(ROOT/f"models/integration/{name}.json"))
    response = serve(request)
    if check(request,response)["status"] != "ok":
        raise ValueError("incomplete example "+name)
    report = response["report"]
    r = {k:item["result"] for k,item in report["steps"].items()}
    summary = dict(request_sha256=request["sha256"],calls=report["calls"],results=project(name,r))
    outputs = {name+".json":(json.dumps(summary,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode(),
               name+".csv":_csv(summary)}
    if name=="public":
        outputs["public.png"] = png(r["portfolio"])
    if name=="transport":
        outputs["transport.png"] = encode(r["routes"],"png")
    # The titles/metadata of these three views include the upstream runtime digest.
    local = {}
    if name=="science":
        local = {k:draw(r[k]) for k in ("surface","trace")}
    if name=="industry":
        local["nominal"] = png(r["nominal"])
    return response,outputs,local


def replay(destination=None, strict=False):
    if PATH.read_text(encoding="utf-8") != encoded():
        raise ValueError("inventory mismatch")
    if destination:
        destination.mkdir()
    else:
        catalog = read(ROOT/"verification/catalog-005-J.json")
        for path,expected in catalog["sha256"].items():
            if sha256((ROOT/path).read_bytes()).hexdigest()!=expected:
                raise ValueError("registered file differs "+path)
    hashes, local, differences = {}, {}, []
    for name in NAMES:
        first = trial(name)
        if first != trial(name):
            raise ValueError("unstable response or rendering "+name)
        response,outputs,images = first
        local[name] = dict(response=response["sha256"],
                           plots={k:sha256(v).hexdigest() for k,v in images.items()})
        for path,data in outputs.items():
            hashes[path] = sha256(data).hexdigest()
            if destination:
                (destination/path).write_bytes(data)
            elif hashes[path] != catalog["outputs"][path]:
                if strict or not path.endswith(".png"):
                    raise ValueError("reference mismatch "+path)
                differences.append(path)
    if not destination and hashes.keys()!=catalog["outputs"].keys():
        raise ValueError("missing output")
    return dict(outputs=hashes,runtime_checks=local,rendering_differences=differences)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write",type=Path)
    p.add_argument("--history",action="store_true")
    p.add_argument("--strict-images",action="store_true")
    args = p.parse_args()
    data = replay(args.write,args.strict_images)
    if args.history:
        data["history"] = history()
    print(json.dumps(data,indent=2))
