# StrongBench learning studio

From the repository root run `python3 -m studio` with Python 3.10+ and open
[the studio](http://127.0.0.1:8765/). Use `--port 8770` for a different port.
Stop with Ctrl+C. Restart after editing the source materials.

- Follow the prerequisite links across seven levels. Press **/** to search.
- Filter labs by topic, effort, compute and progress. Estimated times reflect
  the exercise, excluding optional training. The reader supports common
  Markdown blocks. Open source and artifact links on GitHub for full files.
- Select a pathway to follow a suggested practice sequence. The map resumes
  the first unfinished lab in that sequence. Shared labs count across paths.
  Use the [reference index](../curriculum/lab-references.md) to open each self-check.
- Use the matrix to choose evidence and mark labs complete
  as a personal record. Draft a writeup for each lab or project. Preview and
  download the Markdown before clearing browser storage.
- Compare sampled postings and courses by region or provider. Read the
  [collection method](../industry/README.md) before drawing conclusions.
- Use the [public practical](../capstones/core-practical/README.md) locally.
  Progress and writeups are self-reported. They carry no assessment result.

The standard-library server listens on IPv4 loopback and serves four routes.
It has no account system, uploads, remote scripts or code execution endpoint.
It reads Markdown from curriculum directories at startup, so use a clean
checkout containing only public materials. Keep private work outside it.
Browser storage is specific to the browser profile, host and port. Avoid
shared profiles. Links to providers and GitHub require internet access.

For contributors, maintain level metadata in [the catalog](__init__.py),
lab objectives in level indexes, [readings](../curriculum/references.md)
and [paths](../tracks/pathways.json) at their sources. Test with
`python3 -m pytest studio` and `node --check studio/app.js`. See the [release guide](../docs/launch-readiness.md)
for the browser rehearsal and its optional Node dependencies.
