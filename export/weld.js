// Run in a fresh worker so a large outline never blocks the tester.
async function weldLine({ text, alternate, fontData }) {
  if (!text.trim() || /[\r\n\u2028\u2029]/u.test(text)) {
    throw Error("Enter one line of Arabic text to export.")
  }
  if (/[\p{Nd}\p{Script=Latin}]/u.test(text)) {
    throw Error("Export Arabic text only. Set numbers and Latin text separately.")
  }
  const [hb, kit] = await loadWeldLibraries()
  const bytes = Uint8Array.from(atob(fontData), c => c.charCodeAt(0))
  const face = new hb.Face(new hb.Blob(bytes.buffer))
  const font = new hb.Font(face)
  const buffer = new hb.Buffer()
  buffer.addText(text)
  buffer.setDirection(hb.Direction.RTL)
  buffer.setScript("arab")
  buffer.setLanguage("ar")
  hb.shape(font, buffer, [hb.Feature.fromString("ss01=" + Number(alternate))])
  const positions = buffer.getGlyphPositions()
  const glyphs = buffer.getGlyphInfos()
  if (glyphs.some(g => !g.codepoint)) throw Error("Some characters are missing from El Ostaa.")

  const result = kit.NewPath()
  let pen = 0
  try {
    for (const [i, glyph] of glyphs.entries()) {
      const { xOffset, yOffset, xAdvance } = positions[i]
      const x = pen + xOffset
      pen += xAdvance
      const commands = font.glyphToJson(glyph.codepoint)
      if (!commands.length) continue
      const part = kit.NewPath()
      try {
        for (const { type, values } of commands) {
          const [a,b,c,d,e,f] = values
          switch (type) {
            case "M": part.moveTo(x+a, yOffset+b); break
            case "L": part.lineTo(x+a, yOffset+b); break
            case "Q": part.quadTo(x+a, yOffset+b, x+c, yOffset+d); break
            case "C": part.cubicTo(x+a, yOffset+b, x+c, yOffset+d, x+e, yOffset+f); break
            case "Z": part.close(); break
            default: throw Error("Unsupported outline command.")
          }
        }
        if (!result.op(part, kit.PathOp.UNION)) throw Error("Could not weld the outlines.")
      } finally {
        part.delete()
      }
    }

    const { fLeft, fBottom, fRight, fTop } = result.computeTightBounds()
    const w = fRight - fLeft, h = fBottom - fTop
    if (!(w > 0 && h > 0)) throw Error("No visible outlines to export.")
    // Work in font units. Flip the y-axis only after union, as in sources/weld.py.
    // PathKit can return either direction for each contour. Make counters run
    // opposite to outer paths, including in importers that ignore fill-rule.
    function orient(commands) {
      const loops = []
      let loop
      for (const cmd of commands) {
        if (cmd[0] === 0) {
          if (loop) throw Error("Unclosed contour.")
          loop = []
        }
        if (!loop) throw Error("Invalid contour.")
        loop.push(cmd)
        if (cmd[0] === 5) {
          const shape = kit.FromCmds(loop)
          loops.push({ commands:loop, shape, box:shape.computeTightBounds() })
          loop = null
        }
      }
      if (loop) throw Error("Unclosed contour.")

      // Signed integral of x dy - y dx for lines and quadratic Béziers.
      function area(cmds) {
        const cross = ([x,y],[u,v]) => x*v - y*u
        const start = cmds[0].slice(1)
        let prev = start, sum = 0
        for (const c of cmds.slice(1)) {
          const end = c[0] === 5 ? start : c.slice(-2)
          const mid = c.slice(1,3)
          if (c[0] === 2) {
            sum += (2*cross(prev,mid) + 2*cross(mid,end) + cross(prev,end))/3
          } else if (c[0] === 1 || c[0] === 5) {
            sum += cross(prev,end)
          } else throw Error("Expected a TrueType quadratic outline.")
          prev = end
        }
        return sum
      }

      function reverse(cmds) {
        const back = [[0,...cmds.at(-2).slice(-2)]]
        for (let i=cmds.length-2; i>0; --i) {
          back.push([...cmds[i].slice(0,-2), ...cmds[i-1].slice(-2)])
        }
        return [...back,[5]]
      }

      try {
        return loops.flatMap(inner => {
          let hole = false
          const a = inner.box
          for (const outer of loops) {
            const b = outer.box
            if (inner === outer || a.fLeft < b.fLeft || a.fRight > b.fRight ||
                a.fTop < b.fTop || a.fBottom > b.fBottom) continue
            const hit = kit.MakeFromOp(inner.shape, outer.shape, kit.PathOp.INTERSECT)
            if (!hit) throw Error("Could not check the counters.")
            if (hit.toCmds().length) hole = !hole
            hit.delete()
          }
          // SVG inverts the y-axis, so an outer path starts clockwise in font space.
          return (area(inner.commands) > 0) === hole ? inner.commands : reverse(inner.commands)
        })
      } finally {
        for (const item of loops) item.shape.delete()
      }
    }

    const verbs = ["M", "L", "Q", null, "C", "Z"]
    let contours = 0
    const path = orient(result.toCmds()).map(([verb, ...coords]) => {
      const op = verbs[verb]
      if (op === "Z") contours++
      return op + coords.map((v,i) => {
        const value = i % 2 ? fBottom-v : v-fLeft
        if (!Number.isFinite(value)) throw Error("Invalid path coordinate.")
        return Number(value.toFixed(6))
      }).join(" ")
    }).join("")
    if (!contours) throw Error("Could not close all outlines.")
    return { path, contours, w, h, viewBox: `0 0 ${w} ${h}` }
  } finally {
    result.delete()
  }
}

// Physical size only changes the SVG viewport. Keep the welded paths in font units.
function sizeWeldedLine({ path, viewBox, w, h }, width) {
  const height = width * h / w
  if (!Number.isFinite(width) || !Number.isFinite(height) || width <= 0) {
    throw Error("Enter a valid width in millimetres.")
  }
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}mm" height="${height.toFixed(8)}mm" viewBox="${viewBox}">
  <path fill="#000000" fill-rule="evenodd" d="${path}"/>
</svg>
`
  return { width, height, svg }
}
