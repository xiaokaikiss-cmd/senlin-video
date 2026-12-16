// Optional OpenCode V2 server plugin. Only a paired, active senlin-video phase
// can write events. Never clone a request, consume a body or change a retry.
import { readFileSync, readdirSync, realpathSync, statSync, utimesSync, writeFileSync } from "node:fs"
import { join, resolve } from "node:path"
import { randomUUID } from "node:crypto"

const toolCodes = new Map(Object.entries({
  shell: "shell", bash: "shell", read: "read", edit: "write", write: "write", apply_patch: "write",
  view_image: "image", websearch: "search", webfetch: "web",
}))

function valid({folder, nonce}, pulse = false) {
  const active = join(folder, "active.json")
  if (realpathSync(active) !== active) return false
  const phase = JSON.parse(readFileSync(active, "utf8"))
  if (phase.nonce !== nonce) return false
  // All paired phases, including audio, use their own marker. Never start
  // a sampler here or recreate a lease that was revoked on delivery.
  if (pulse && phase.watch && !process.env.PYTEST_CURRENT_TEST &&
      !/^(0|false|no|off)$/i.test((process.env.SENLIN_NETWORK_WATCH || "").trim())) {
    try {
      const info = statSync(active)
      const now = Date.now() / 1000
      if (info.nlink === 1 && Math.abs(now - info.mtimeMs / 1000) < phase.watch_idle)
        utimesSync(active, now, now)
    } catch {
      // Record the event even if the filesystem cannot update timestamps.
    }
  }
  return true
}

function claim(root, event) {
  if (!["bash", "shell", "powershell"].includes(event.tool) || event.status !== "completed") return
  const command = event.input?.command
  if (typeof command !== "string" || !/\brea[-_]video(?:\.exe)?['"]?\s+trace\b[\s\S]*?\sstart\s/.test(command)) return
  const matches = new Set(JSON.stringify(event.result || {}).match(/senlin-phase:[A-F0-9]{12}:[a-f0-9]{32}\b/g))
  if (matches.size !== 1) return
  const [, id, nonce] = [...matches][0].split(":")
  const base = realpathSync(root)
  const dirs = readdirSync(base).filter(x => /^\d{8}_\d{6}_.+_/.test(x) && x.endsWith("_" + id))
  if (dirs.length !== 1) return
  const folder = join(base, dirs[0], "timing", "agent")
  if (!valid({folder, nonce})) return
  writeFileSync(join(folder, "owner-" + nonce + ".json"), '{"opencode":true}', {flag: "wx"})
  return {folder, nonce, tools: new Map(), pending: new Map(), failed: new Set(), retries: new Map()}
}

function save(state, kind, start, stop, status, code, http_status) {
  if (!start || start > stop) return
  const data = {source: "opencode", kind, start, stop, status, code}
  if (Number.isInteger(http_status) && http_status >= 100 && http_status <= 599) data.http_status = http_status
  writeFileSync(join(state.folder, "span-" + randomUUID() + ".json"), JSON.stringify(data), {flag: "wx"})
}

export default {
  id: "senlin-video-timing",
  async setup(ctx) {
    const root = resolve(ctx.location.directory, process.env.SENLIN_TRACE_ROOT || "out")
    const sessions = new Map()
    function observe(name) {
      return event => {
        const id = event.sessionID
        if (!id) return
        try {
          const now = Date.now() / 1000
          if (name === "prompt") {
            sessions.delete(id)
            return
          }
          if (name === "execute.after") {
            const pair = claim(root, event)
            if (pair) {
              sessions.set(id, pair)
              return
            }
          }
          const state = sessions.get(id)
          if (!state) return
          const pulse = (name.startsWith("execute.") && event.id) ||
                        (name.startsWith("http.") && event.kind === "primary") || name === "retry"
          if (!valid(state, pulse)) {
            sessions.delete(id)
            return
          }
          const {tools, retries, pending, failed} = state
          const key = event.agent
          if (name === "execute.before" && event.id) {
            tools.set(event.id, now)
          } else if (name === "execute.after" && event.id) {
            save(state, "tool", tools.get(event.id), now, event.status === "error" ? "error" : "ok",
                 toolCodes.get(event.tool) || "tool")
            tools.delete(event.id)
          } else if (name === "http.request" && event.kind === "primary") {
            save(state, "retry", retries.get(key), now, "ok")
            retries.delete(key)
            failed.delete(key)
            // There is no stable ID for distinct simultaneous requests by the same agent.
            const old = pending.get(key)
            pending.set(key, old ? {depth: old.depth + 1} : {depth: 1, start: now})
          } else if (name === "http.response" && event.kind === "primary") {
            const http = event.response.status
            const call = pending.get(key)
            if (!call || --call.depth > 0) return
            save(state, "model", call.start, now, http >= 400 ? "error" : "ok", undefined, http)
            if (call.start && http >= 400) failed.add(key)
            pending.delete(key)
          } else if (name === "retry") {
            const call = pending.get(key)
            if (call && --call.depth > 0) return
            pending.delete(key)
            if (call?.start) save(state, "model", call.start, now, "error", undefined, event.error?.status)
            else if (!failed.has(key)) return
            failed.delete(key)
            if (event.decision?.retry === true) retries.set(key, now)
            else retries.delete(key)
          }
        } catch {
          // Timings are best effort. A lost marker or an unwritable file ends observation.
          sessions.delete(id)
        }
      }
    }
    for (const name of ["prompt", "http.request", "http.response", "retry"])
      await ctx.session.hook(name, observe(name))
    for (const name of ["execute.before", "execute.after"])
      await ctx.tool.hook(name, observe(name))
    return () => sessions.clear()
  }
}
