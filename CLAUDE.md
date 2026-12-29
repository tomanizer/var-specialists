# VaR Specialist Agents

Follow the shared [project instructions](AGENTS.md) for the architecture,
coding conventions, safety boundaries and test commands. The [README](README.md)
covers the CLI and Python API.

Keep the Python layer small and the methodology in editable Markdown.
Write for quantitative practitioners. Test changes to routing with
`python3 -m unittest tests.test_routing`. Test the optional Anthropic adapter
with its offline transport. See the [alpha checks](docs/alpha.md) before
building distributions.
