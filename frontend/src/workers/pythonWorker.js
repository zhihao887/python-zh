let pyodideReadyPromise
const pyodideModuleUrl = new URL('/pyodide/pyodide.mjs', self.location.origin).toString()
const importExternalModule = new Function('url', 'return import(url)')

async function getPyodide() {
  if (!pyodideReadyPromise) {
    pyodideReadyPromise = importExternalModule(pyodideModuleUrl).then(({ loadPyodide }) => loadPyodide({
      indexURL: new URL('/pyodide/', self.location.origin).toString()
    }))
  }
  return pyodideReadyPromise
}

self.onmessage = async (event) => {
  const { id, code } = event.data
  const startedAt = performance.now()
  const stdout = []
  const stderr = []

  try {
    const pyodide = await getPyodide()
    pyodide.setStdout({ batched: (text) => stdout.push(text) })
    pyodide.setStderr({ batched: (text) => stderr.push(text) })
    await pyodide.runPythonAsync(code)
    self.postMessage({
      id,
      output: stdout.join('\n').trimEnd(),
      errorMessage: stderr.join('\n').trimEnd(),
      durationMs: Math.round(performance.now() - startedAt)
    })
  } catch (error) {
    self.postMessage({
      id,
      output: stdout.join('\n').trimEnd(),
      errorMessage: error?.message || String(error),
      durationMs: Math.round(performance.now() - startedAt)
    })
  }
}
