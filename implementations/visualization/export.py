"""UTF-8 data exchanges and inert, standalone images from a single numeric document."""
import base64
import csv
import html
import io
import json

from ..pipeline.control import MAX_BYTES
from ..service import strict_loads
from .plots import compile_plot, figure
from .style import style

FORMATS = ("json", "csv", "svg", "png", "html")
NOTES = {
    "attributes": "棒は度数を標本数と階級幅で割った密度です。曲線は推定値です。主成分の省略率は基準時に対する値です。",
    "terrain": "矢印は正勾配、白線は等高線です。鞍点の交線を除いて格子から補間します。制約がある場合は平面図で実行可能部を確認してください。",
    "evolution": "時点間の線は表示の補助です。確率法則と乱数による一つの軌跡は区別してください。",
    "overlay": "丸と三角は同一基準への射影です。ポテンシャルの高さは属性密度を表しません。",
}


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _csv(document):
    # JSON cell strings retain quotes. No spreadsheet formulas or inferred missing data.
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(("pointer", "type", "value_json"))

    def visit(path, value):
        if isinstance(value, (dict, list)):
            obj = isinstance(value, dict)
            writer.writerow((path, "object" if obj else "array", len(value)))
            for k in sorted(value) if obj else range(len(value)):
                part = str(k).replace("~", "~0").replace("/", "~1")
                visit(path+"/"+part, value[k])
        else:
            kind = {type(None): "null", str: "string", int: "integer", float: "number", bool: "boolean"}
            writer.writerow((path, kind[type(value)], _json(value)))

    visit("", document)
    return stream.getvalue().encode()


def _html(doc, svg):
    title = html.escape(doc["source"]["title"])
    locator = html.escape(doc["source"]["locator"])
    image = base64.b64encode(svg).decode("ascii")
    return f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; base-uri 'none'">
<title>{title} | MathCat</title>
<style>
body{{background:#eef3f1;color:#142f43;font:16px/1.7 system-ui;margin:2vw}}
main{{max-width:1160px;margin:auto}}img{{width:100%;height:auto}}
details{{background:white;padding:1em;margin-top:1em}}summary{{cursor:pointer}}
pre{{overflow:auto;max-height:50vh;font-size:.84rem}}small{{overflow-wrap:anywhere;color:#4c6677}}
</style></head><body><main>
<img src="data:image/svg+xml;base64,{image}" alt="{title}">
<p>{NOTES[doc["target"]]} 因果関係や実データへの予測精度は未検証です。</p>
<small>出典　{locator}<br>入力 SHA-256　{doc["data_sha256"]}</small>
<details><summary>数値と表示条件を調べる（JSON）</summary><pre>{html.escape(json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False))}</pre></details>
</main></body></html>
""".encode()


def export(request, formats=FORMATS):
    """Return {format: bytes}. Only named, local encoders are available."""
    names = tuple(formats)
    if not names or set(names)-set(FORMATS):
        raise ValueError("unknown output format")
    doc = compile_plot(request)
    result = {}
    if "json" in names:
        result["json"] = (_json(doc)+"\n").encode()
    if "csv" in names:
        result["csv"] = _csv(doc)
    if set(names) & {"png", "svg", "html"}:
        with style():
            fig = figure(doc)
            try:
                if "png" in names:
                    buf = io.BytesIO()
                    fig.savefig(buf, format="png", dpi=110, metadata={"Software": "MathCat 005-F"})
                    result["png"] = buf.getvalue()
                if "svg" in names or "html" in names:
                    buf = io.BytesIO()
                    fig.savefig(buf, format="svg", metadata={"Date": None, "Creator": "MathCat 005-F"})
                    # Matplotlib emits trailing blanks in line-wrapped SVG paths.
                    svg = b"\n".join(line.rstrip(b" \t") for line in buf.getvalue().split(b"\n"))
                    if "svg" in names:
                        result["svg"] = svg
                    if "html" in names:
                        result["html"] = _html(doc, svg)
            finally:
                fig.clear()
    return result


def render(raw, fmt):
    if len(raw) > MAX_BYTES:
        raise ValueError("visualization input byte limit exceeded")
    return export(strict_loads(raw.decode("utf-8")), [fmt])[fmt]
