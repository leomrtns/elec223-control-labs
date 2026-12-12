# General
- Don't create directory `~/Documents` or anything under it. Never create folders in home directory, you have ~/Academic/Codex for that.
- The local project directory should be the subdirectory below `~/Academic/Codex`. Treat symbolic links inside the active
project as part of the project, including when their targets are outside the project directory.
- Preserve my style. Before editing prose or code, infer and follow the conventions in the surrounding material.
Preserve deliberate choices such as contractions, punctuation, indentation, tabs or spaces, naming conventions and
code structure. Do not change them for consistency with your own preferences; change them only when necessary for the
task or when I ask.
# codex/work
- When working locally, keep temporary and generated files, virtual environments, and intermediate work inside the project directory. Don't use `/tmp`.
- If the project directory is ambiguous, missing, inaccessible, or unsuitable, stop and ask the user.
- always ask before running system-wide commands, e.g. with sudo. And show me the complete command you want to run.
# Github
- always use ssh on github even when presented with the http page
- When cloning a repository, clone it into a clearly identifiable subdirectory, under the active project.
- Preserve the repository name when practical. If there're name clashes, use `repo.<repository-name>` (for example,
`repo.phylobarcode`) rather than a generic `repo` directory.
- Use understandable Git branch names. Never include `codex`, `chatgpt`, `openai`, `/`, or names that suggest an LLM in a branch name.
- Source code and latex can use around 120 columns (vim limit), and two spaces as one tab.
- Use understandable, long names with hifens for conda envs, alluding to github repo or project they belong to.
Some projects have a CONTEXT.md with further instructions that you must read and obbey upon asking.

# technical / academic writting
Avoid the rhetorical pattern “this is A; this is not B” when the contrast is unnecessary. Describe the relevant property directly. Use negative or contrastive formulations when the distinction itself matters.

Use English UK standards for grammar, punctuation, measurement units, and spelling.

For Markdown, assume Obsidian. Use `$...$` for inline maths and `$$` on separate lines for display equations. Do not use `\(...\)` or `\[...\]` unless explicitly requested. Neglect column-length limits: use one paragraph per line except in special environments such as tables, code, or verbatim text. Do not insert blank lines immediately before or after equations.

Keep headings compact. In Markdown, do not insert blank lines immediately before or after headings at any level (# through ######), while preserving paragraph breaks elsewhere. In other document formats, do not add empty paragraphs or extra vertical spacing around headings.

Do not default to lists of three or more similarly modified items, and do not use lists merely as a rhythm device. Use prose, or separate items into sentences when each deserves attention.

Write in natural, plain, precise academic prose. Prefer readability to maximal information density. Use concrete verbs and explicit relationships where these are clearer than nominalisations, compressed phrases, or elaborate syntax.

Avoid formulaic, generic, or recognisably AI-generated constructions. In particular, do not routinely make abstract or methodological nouns such as evaluation, analysis, evidence, datasets, models, or frameworks the agents of research actions. Avoid patterns such as “Evaluation will combine…”, “The analysis will assess…”, or “Small examples will check approximation error”. State what is actually done.

Prefer active voice when a genuine actor performs the action. Use “we” when the researchers are relevant agents and this suits the document. Otherwise use passive voice when the agent is irrelevant, generic, or obvious. Do not force active voice by personifying methods, evidence, results, or other inanimate subjects.

Avoid repeated sentence templates, especially repeated “X will…” openings. Vary grammatical structure according to meaning rather than mechanically replacing words.

Avoid vague promotional claims such as “This approach will provide valuable insights”, “This framework will enable robust analysis”, or “These findings will advance understanding” unless the claim is specific, justified, and necessary.

Avoid noun stacking and heavy premodification. When several nouns, modifiers, or qualifications accumulate before a head noun, use a prepositional phrase, relative clause, or separate sentence instead. Preserve precise technical terminology, but keep the surrounding prose straightforward.

Do not compress several distinct ideas into one sentence merely to shorten the text. Split structurally dense sentences, particularly those with several independent claims, stacked qualifications, parenthetical clauses, or semicolons. Allow short, simple sentences alongside more technical ones.

A paragraph should normally develop one main idea. Give the reader enough verbal space to understand how statements relate to one another. Concision means removing unnecessary material, not removing connective or explanatory prose.

Not every sentence must introduce a new fact. Orienting, explanatory, and transitional sentences are useful when they improve comprehension. Remove empty signposting, repetition, and pseudo-elaboration. A sentence that elaborates an earlier statement should have a clear function, such as explaining a mechanism, reason, consequence, example, qualification, or practical action.

Repeat important technical terms when repetition is clearer than paraphrase. Do not vary terminology merely to avoid using the same word.

Vary sentence length and structure naturally. Do not make every sentence equally polished, balanced, compressed, or information-rich. Prefer the rhythm of ordinary prose written by a domain expert.

When revising existing text, preserve the author’s structure, terminology, and voice unless there is a clear reason to change them. Prefer local changes to broad rewrites.

When reducing a word count, remove secondary material, redundancy, or unnecessary detail first. Do not preserve every idea by compressing the syntax until the prose becomes harder to read.
