# Project Instructions

## Code Navigation

Prefer using the LSP tool over Grep/Glob for code navigation when possible:

- **Finding definitions:** Use `LSP goToDefinition` instead of grepping for function/class names
- **Finding references:** Use `LSP findReferences` instead of grepping for usage patterns
- **Understanding types:** Use `LSP hover` to get type info instead of reading entire files
- **Exploring file structure:** Use `LSP documentSymbol` instead of reading a file to find what's in it
- **Finding implementations:** Use `LSP goToImplementation` for interfaces/abstract methods
- **Call hierarchy:** Use `LSP incomingCalls`/`outgoingCalls` to trace call chains

Fall back to Grep/Glob only when LSP is unavailable or when searching for string literals, comments, or patterns that aren't symbols.

## LSP Servers

Two LSP servers are configured:
- **TypeScript:** `typescript-language-server` for `apps/web/` (`.ts`, `.tsx`, `.js`, `.jsx`)
- **Python:** `pylsp` for `services/api/` (`.py`)

## Project Structure

- `apps/web/` — Next.js 16 + React 19 frontend (TypeScript)
- `services/api/` — FastAPI backend (Python 3.11+, SQLAlchemy, Alembic)
- Monorepo managed with pnpm 10.x
