const DEFAULT_TIMEOUT_MS = 4000

export class PythonRunner {
  constructor() {
    this.worker = null
    this.callbacks = new Map()
    this.nextId = 1
  }

  run(code, timeoutMs = DEFAULT_TIMEOUT_MS) {
    this.ensureWorker()
    const id = this.nextId++

    return new Promise((resolve, reject) => {
      const timeoutId = window.setTimeout(() => {
        this.callbacks.delete(id)
        this.restartWorker()
        reject(new Error('运行超时：这段代码可能进入了无限循环，请检查循环条件。'))
      }, timeoutMs)

      this.callbacks.set(id, {
        resolve: (result) => {
          window.clearTimeout(timeoutId)
          resolve(result)
        },
        reject: (error) => {
          window.clearTimeout(timeoutId)
          reject(error)
        }
      })

      this.worker.postMessage({ id, code })
    })
  }

  dispose() {
    if (this.worker) {
      this.worker.terminate()
      this.worker = null
    }
    this.callbacks.clear()
  }

  ensureWorker() {
    if (this.worker) {
      return
    }

    this.worker = new Worker(new URL('../workers/pythonWorker.js', import.meta.url), { type: 'module' })
    this.worker.onmessage = (event) => {
      const callback = this.callbacks.get(event.data.id)
      if (!callback) {
        return
      }
      this.callbacks.delete(event.data.id)
      callback.resolve(event.data)
    }
    this.worker.onerror = (event) => {
      const error = new Error(event.message || 'Python 运行器加载失败')
      for (const callback of this.callbacks.values()) {
        callback.reject(error)
      }
      this.callbacks.clear()
      this.restartWorker()
    }
  }

  restartWorker() {
    if (this.worker) {
      this.worker.terminate()
    }
    this.worker = null
  }
}
