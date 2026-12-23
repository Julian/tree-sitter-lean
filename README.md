# tree-sitter-lean

A [tree-sitter](https://tree-sitter.github.io/) grammar for the
[Lean 4](https://lean-lang.org/) theorem prover.

The parser is designed to be a drop-in for Neovim's `nvim-treesitter`
and any other editor that consumes tree-sitter grammars. Highlight,
fold, indent, locals, and injection queries live under `queries/`.

## What this is

A **static concrete-syntax** parser for the parts of Lean 4 that
matter to editor tooling: highlighting, folding, indentation,
scope-aware features. Coverage is still [far from
complete](#coverage). Node names mirror Lean's own `SyntaxNodeKind`s
where doing so costs nothing — `Lean.Parser.Command.import` becomes
`import`, `Lean.Parser.Term.app` becomes `app`. Highlight captures use
the nvim-treesitter naming that maps back to Lean's
[`SemanticTokenType`][stt] vocabulary, so cold-start coloring lines up
with what the LSP server emits at runtime.

[stt]: https://github.com/leanprover/lean4/blob/master/src/Lean/Data/Lsp/LanguageFeatures.lean

## What this is *not*

A faithful reproduction of Lean's parser. Lean's parser is dynamic and
extensible: users register new tokens, notation, and categories at
runtime, and macros expand inside a `Syntax` tree the parser
materializes. Tree-sitter is LR(1) + GLR over a static grammar — it
*cannot* model any of that.

Concretely, this grammar does **not** support:

- User-defined `notation` / `syntax` / `macro` extensions. The
  `notation`, `prefix`, `infix`, `infixl`, `infixr`, `postfix`,
  `syntax`, `macro`, and `macro_rules` commands themselves parse, but
  uses of the operators they introduce inside other code are only
  recognized when they're already in the static operator table.
- The full set of Mathlib tactics. Tactics are uniformly parsed as
  generic term-shaped invocations; tooling can dispatch on the head
  identifier of an `app` node for highlighting.
- Attributes on individual structure fields. Multi-name fields
  (`x y : T`) parse, but only the first name is the field's `name`; the
  others end up in its `binders`.

`end` is treated as a top-level command rather than a nested closer.
Files in lean4 and Mathlib routinely leave namespaces unclosed
relative to a strict scope discipline, and a flat `end` recovers
better.

## Coverage

About 13% of the files in Mathlib and 32% of those in Lean's own `src`
directory parse without any error (December 2026). In the others, the
errors are usually local, but can affect everything up to the next
declaration or beyond. Common syntax that is still missing:

- `calc` blocks
- anonymous `have : T := …`
- `let pat := e | alternative`
- several patterns in one alternative (`| a | b => …`)
- `if … then …` without `else` in `do` blocks
- tactic clauses with patterns, such as `rcases h with ⟨x, y⟩`

Some syntax parses without an error, but not into a useful tree: the
lines of a `·` block and a `termination_by` clause become arguments of a
single application.

## Layout

Tactic and do blocks use the external scanner's indent stack. A
newline-introduced indented region opens a block; subsequent same-
indent lines are separators; a dedent or a closing bracket closes the
block. EOF closes every open block. Unlike in Lean, a block can't start
on the same line as its `by` or `do` and continue on the next.

## State-count budget

The generated `parser.c` is currently about 19 MB, with 4,000 states,
and compiles to a library of 3.5 MB. The grammar intentionally keeps
tactic and do-element vocabularies generic to avoid LR state
explosion. Two things are expensive, so double-check the budget after
changing them:

- Choices and optional parts in the middle of a rule, especially before
  a `_term`. Move them into a hidden rule.
- A `_term` followed by something no other `_term` is followed by, if it
  is an external token or overlaps with another token. Each such place
  needs its own copy of all term states.

## Layout

```
grammar.js               — grammar definition
src/scanner.c            — external scanner (identifiers, comments,
                           raw strings, indent tracking)
queries/
  highlights.scm         — syntax highlighting
  injections.scm         — markdown injection in doc-comments
  locals.scm             — scope-aware definition/reference tracking
  folds.scm              — block-level folds
  indents.scm            — auto-indent hints
test/corpus/             — tree-sitter test corpus
```

## Development

```sh
tree-sitter generate
tree-sitter test
```

CI checks the generated files against the output of the [nightly
tree-sitter CLI][nightly], so use that one to generate them. It is also
about ten times faster at it than version 0.27.3.

[nightly]: https://github.com/tree-sitter/tree-sitter/releases/tag/nightly

`prek` (drop-in for pre-commit) is configured via
`.pre-commit-config.yaml`.

## License

MIT — see [LICENSE](LICENSE).
