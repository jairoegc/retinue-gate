// ----------------------------------------------------------------------------
//  FILE     code_mode.ts
//  PURPOSE  Judge a Code Mode `execute` payload before the guards see a tool
//           name they cannot trust.
//  PART OF  retinue (gate/opencode)
//  CREATED  2026-11-11
// ----------------------------------------------------------------------------
//  WHY      OpenCode routes every Code Mode tool call through one `execute`
//           tool, so a summon arrived at the guards as an unknown tool and
//           cost an approval it did not deserve. This file reads the payload
//           instead of guessing.
//  READ     Fail closed: only a payload whose calls are all allow-listed is
//           allowed through, and even then the secrets guard reads the text.
//           Anything else falls back to the old path (unknown tool, approval).
//  GOTCHA   A static scan is not a sandbox. `tools[name]()` and any dynamic
//           access are refused outright, and a payload with no call at all is
//           refused too: silence is not evidence.
//  FORM     Dotted call paths are read: `tools.name(`, `tools.namespace.name(`
//           and `tools.namespace.namespace.name(` (OpenCode 2.6.7's catalog
//           calls rename `opencode.session.rename`). A call is named by its
//           full dotted path, the Code Mode catalog's own name, and the
//           allow-list holds those qualified names, so
//           `tools.other.session.rename(` never borrows
//           `opencode.session.rename`. A top-level name is its own name.
//           Bracket access stays refused.
// ----------------------------------------------------------------------------

import { tool } from "./product"

// The only tools a Code Mode payload may call without an approval. Each entry
// is a state change the operator asked for, in this household and nowhere
// else: summing a session, and naming one (a title leaves the machine with no
// content but itself).
// Names are qualified: a top-level tool is its own name, a namespaced one is
// its full dotted path as the Code Mode catalog writes it (design D2). So
// `tools.other.session.rename(` never borrows `opencode.session.rename`.
export const CODE_MODE_ALLOWED: ReadonlySet<string> = new Set([
  tool("spawn"),
  tool("close"),
  "opencode.session.rename",
  // OpenCode 2.2.7's two-part name; kept so a rollback still renames without
  // a card. Both entries are the same rename and nothing adjacent.
  "opencode.session_rename",
])

export type CodeVerdict = { allowed: boolean; reason: string; calls: string[] }

// `tools.name(` or `tools.a.b(`; group 1 is the dotted path, spaces around
// the dots included so `tools.opencode . session . rename (` reads the same.
const CALL = /\btools\s*\.\s*([A-Za-z0-9_]+(?:\s*\.\s*[A-Za-z0-9_]+)*)\s*\(/g
const INDEXED = /\btools\s*\[/
// A payload that reaches for the tools object any other way than a dotted
// direct call is not inspectable, so it is not allowed.
const SUSPICIOUS = /\btools\b(?!\s*\.\s*[A-Za-z0-9_]+(?:\s*\.\s*[A-Za-z0-9_]+)*\s*\()/

// A string literal cannot call anything, and prose mentioning "tools" made
// the scan refuse honest payloads. Code inside a string is inert; blank it out
// before judging what is code.
const STRING = /"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`/g

export function stripStrings(code: string): string {
  return (code ?? "").replace(STRING, '""')
}

export function inspectCodeMode(code: string): CodeVerdict {
  const text = stripStrings(code)
  if (INDEXED.test(text)) {
    return { allowed: false, reason: "indexed access to tools", calls: [] }
  }
  const calls = [...text.matchAll(CALL)].map((m) => m[1].replace(/\s*\.\s*/g, "."))
  if (calls.length === 0) {
    return { allowed: false, reason: "no tool call in the payload", calls }
  }
  const disallowed = calls.filter((name) => !CODE_MODE_ALLOWED.has(name))
  if (disallowed.length > 0) {
    return {
      allowed: false,
      reason: `calls ${[...new Set(disallowed)].join(", ")}`,
      calls,
    }
  }
  if (SUSPICIOUS.test(text.replace(CALL, " "))) {
    return { allowed: false, reason: "tools used other than as tools.name(", calls }
  }
  return { allowed: true, reason: "", calls }
}
