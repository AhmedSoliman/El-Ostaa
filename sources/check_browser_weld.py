"""Compare the browser worker's SVGs to the Python exporter. Requires Node.js 22+."""

from base64 import b64encode
import json
from pathlib import Path
import subprocess
from xml.etree import ElementTree as ET

import pathops as sk
from fontTools.svgLib.path import parse_path

from weld import export

ROOT = Path(__file__).resolve().parents[1]
# Exercise the same offline scripts as the browser, without npm or a browser install.
NODE = """
const fs = require("node:fs"), vm = require("node:vm")
const context = vm.createContext({
  atob, console, TextDecoder, TextEncoder, setTimeout, clearTimeout,
  URL, performance, self: {location: {href:"blob:null/1"}}
})
for (const name of ["libraries", "font", "weld"]) {
  vm.runInContext(fs.readFileSync("export/" + name + ".js", "utf8"), context)
}
;(async () => {
  const engine = context.loadWeldLibraries()
  context.loadWeldLibraries = () => engine
  const lines = JSON.parse(fs.readFileSync(0, "utf8"))
  const output = []
  for (const [text,width,alternate] of lines) {
    const paths = await context.weldLine({text,alternate,fontData:context.ostaaFont})
    output.push(context.sizeWeldedLine(paths,width).svg)
  }
  process.stdout.write(JSON.stringify(output))
})().catch(e => {console.error(e.message);process.exitCode=1})
"""


def read_svg(svg):
    root = ET.fromstring(svg)
    assert len(root) == 1 and root[0].tag == "{http://www.w3.org/2000/svg}path"
    d = root[0].attrib["d"]
    assert d.count("M") == d.count("Z") > 0
    path = sk.Path()
    parse_path(d, path.getPen())
    return root, path


def check():
    encoded = b64encode((ROOT / "fonts/ttf/elostaa/ElOstaa-Regular.ttf").read_bytes()).decode(
        "ascii"
    )
    assert f'"{encoded}"' in (ROOT / "export/font.js").read_text(), (
        "Run sources/webfonts.py"
    )
    cases = [
        ("الشعب يريد الكلام الكبير", 300, False),
        ("يا حلاوه يا ولاد", 142.5, False),
        ("الخطة ب", 240, True),
        ("الخطة ب", 240, False),
        ("نَجَّار", 120, False),
        ("ٹڈڑ ں ھ ہ ے ݣ", 220, False),
        ("بٮب بٯب بڡب ۛ", 160, False),
        ("خَطّ الْأُسْطَى", 250, False),
        ("شَمْس نَقْش مِقَصّ مِقْبَض", 175, False),
        ("س ش ص ض ف ـف", 200, False),
        ("مُبَرْمِج حَالِيًّا، نَجَّار مُسْتَقْبَلًا", 300, False),
    ]
    out = subprocess.check_output(
        ["node", "-e", NODE], input=json.dumps(cases), text=True, cwd=ROOT
    )
    for case, svg in zip(cases, json.loads(out), strict=True):
        a, p = read_svg(svg)
        b, q = read_svg(export(*case))
        for dim in ("width", "height"):
            assert abs(float(a.attrib[dim][:-2]) - float(b.attrib[dim][:-2])) < 0.001, (
                case
            )
        assert len(list(p.contours)) == len(list(q.contours)), case
        # Test both winding-based and even-odd SVG importers.
        for fill in (sk.FillType.WINDING, sk.FillType.EVEN_ODD):
            p.fillType = q.fillType = fill
            difference = sk.op(p, q, sk.PathOp.XOR)
            assert sum(c.area for c in difference.contours) < 1, (case, difference.area)
    print(len(cases), "browser SVGs match Python dimensions, contours and fill")


if __name__ == "__main__":
    check()
