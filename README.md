# AI & Automation Readiness Assessment

**Understand your business before investing in AI.**

A practical, evidence-based guide for organisations that want to improve their work, automate processes or use artificial intelligence. It helps managers and technical teams identify real problems, assess readiness and choose the right solution.

## Live website

**[https://abdulwahed-sweden.github.io/ai-automation-readiness/](https://abdulwahed-sweden.github.io/ai-automation-readiness/)**

[Methodology](METHODOLOGY.md) · [Assessment guide](ASSESSMENT.md) · [Report template](REPORT-TEMPLATE.md)

## Start with the problem

- What needs to improve?
- What data, processes and rules are available?
- Is AI the right solution, or would simpler software be better?
- Who may access information, make decisions and approve actions?
- What measurable result should the organisation expect?

The assessment may conclude that AI is not needed. That is a valid result.

## Use the reference

- **[Methodology](METHODOLOGY.md):** the ten assessment areas, evidence rules, recommendations and deliverables.
- **[Assessment guide](ASSESSMENT.md):** interview questions, evidence requirements, inventory and decision templates.
- **[Report template](REPORT-TEMPLATE.md):** a practical format for an organisation's final assessment.
- **Website:** static English pages with a light default theme and optional dark mode.

This is an open, technology-neutral guidance reference, not a certification, automated audit, legal compliance determination or a product that processes customer data. All examples are illustrative. No accounts, backend, analytics or AI requests are required.

Do not upload real client documents, credentials, personal information or completed sensitive assessments to this public repository.

## Local preview

Serve the repository root with a static HTTP server, for example:

```sh
python3 -m http.server 8000
```

Open `http://localhost:8000`. GitHub Pages publishes the root of `main`.

The HTML pages reference content-versioned CSS and JavaScript filenames. When changing one of these assets, update its filename (first seven characters of its Git blob SHA) and all four page references, including the test constants. The unversioned assets remain temporarily for compatibility with cached pages.

Run the dependency-free structural and contrast checks with `python3 tests/check_site.py`.

## License

MIT — [LICENSE](LICENSE).
