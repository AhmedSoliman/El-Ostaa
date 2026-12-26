(() => {
  const byId = id => document.getElementById(id)
  const panel = byId("weld")
  const width = byId("mm")
  const preview = byId("cut-preview")
  let outlines, sized
  const issue = byId("cut-issue")
  const message = byId("export-message")
  const save = byId("save")
  let generation = 0, scripts, worker, timer, downloadRequested

  function load(name) {
    return new Promise((resolve, reject) => {
      const script = document.createElement("script")
      script.src = "export/" + name + ".js"
      script.onload = resolve
      script.onerror = () => reject(Error("Keep the export folder beside index.html and try again."))
      document.head.append(script)
    })
  }

  function invalidate() {
    generation++
    clearTimeout(timer)
    worker?.terminate()
    worker = null
    downloadRequested = false
    outlines = sized = null
    preview.querySelector("path").removeAttribute("d")
    panel.removeAttribute("aria-busy")
  }

  function unavailable(reason) {
    issue.textContent = reason
    save.disabled = true
    message.textContent = ""
  }

  function refreshPreview(delay = 0) {
    invalidate()
    if (!byId("entry").value.trim()) return unavailable("Enter one line of Arabic text.")
    issue.textContent = ""
    save.disabled = false
    panel.setAttribute("aria-busy", "true")
    message.textContent = "Welding outlines…"
    timer = setTimeout(render, delay)
  }

  function download() {
    const link = document.createElement("a")
    const blob = new Blob([sized.svg], {type:"image/svg+xml;charset=utf-8"})
    link.href = URL.createObjectURL(blob)
    link.download = "El-Ostaa-welded-" + sized.width + "mm.svg"
    link.click()
    setTimeout(() => URL.revokeObjectURL(link.href), 30000)
  }

  function resize() {
    if (!outlines) return
    try {
      if (!width.validity.valid) throw Error("Enter a width of at least 0.01 mm.")
      sized = sizeWeldedLine(outlines, width.valueAsNumber)
      save.disabled = false
      const count = outlines.contours
      message.textContent = `${sized.width} × ${sized.height.toFixed(2)} mm · ${count} closed contour${count === 1 ? "" : "s"}`
    } catch (error) {
      sized = null
      save.disabled = true
      message.textContent = error.message
    }
  }

  async function render() {
    const id = generation
    const text = byId("entry").value
    const alternate = byId("sign").getAttribute("aria-pressed") === "true"
    try {
      if (!scripts) {
        scripts = Promise.all(["libraries", "font", "weld"].map(load))
          .catch(error => { scripts = null; throw error })
      }
      await scripts
      if (id !== generation) return
      // Embed the libraries in a worker so the same code runs from file: and HTTPS.
      const code = [loadWeldLibraries.toString(), "\n", weldLine.toString(), `
        self.onmessage = async ({data}) => {
          try { self.postMessage(await weldLine(data)) }
          catch (error) { self.postMessage({error: error.message || "Could not weld this text."}) }
        }`]
      const source = URL.createObjectURL(new Blob(code, {type:"text/javascript"}))
      try { worker = new Worker(source) }
      finally { URL.revokeObjectURL(source) }
      const data = await new Promise((resolve, reject) => {
        worker.onmessage = e => resolve(e.data)
        worker.onerror = () => reject(Error("Could not start the SVG exporter. Check browser support for WebAssembly and workers."))
        worker.postMessage({ text, alternate, fontData:ostaaFont })
      })
      if (id !== generation) return
      if (data.error) throw Error(data.error)
      outlines = data
      const drawing = preview.querySelector("svg")
      drawing.setAttribute("viewBox", data.viewBox)
      drawing.querySelector("path").setAttribute("d", data.path)
      resize()
      if (downloadRequested && sized) download()
    } catch (error) {
      if (id === generation) unavailable(error.message)
    } finally {
      if (id === generation) {
        worker?.terminate()
        worker = null
        panel.removeAttribute("aria-busy")
      }
    }
  }

  panel.addEventListener("submit", event => {
    event.preventDefault()
    if (sized) download()
    else if (panel.hasAttribute("aria-busy")) downloadRequested = true
  })

  // Wait for a pause in typing before starting a fresh worker.
  window.addEventListener("ostaa-text", () => refreshPreview(180))
  width.addEventListener("input", () => {
    downloadRequested = false
    resize()
  })
  window.addEventListener("pagehide", invalidate)
  window.addEventListener("pageshow", event => {
    if (event.persisted) refreshPreview()
  })
  refreshPreview()
})()
