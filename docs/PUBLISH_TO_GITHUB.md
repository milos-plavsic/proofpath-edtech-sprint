# Publishing and verification workflow

The public repository is https://github.com/milos-plavsic/proofpath-edtech-sprint.

The implementation is developed and verified on a feature branch before it is promoted to main. This keeps the initial strategy baseline intact until the exact implementation commit has passed hosted CI.

## Release sequence

1. Publish source, tests, dependency manifests, Dockerfile, smoke scripts and documentation to the feature branch.
2. Verify the live Git tree contains every expected source path.
3. Confirm the branch head commit SHA.
4. Inspect the GitHub Actions workflow run for that exact SHA.
5. Require all automated tests, Docker build, container health and Playwright Chromium browser steps to pass.
6. Correct any failure and repeat the exact-head verification.
7. Fast-forward main only to the successfully verified commit.
8. Re-run CI on main and record the final main SHA and workflow URL in docs/VERIFICATION.md.

An in-progress/queued run is not a pass. Do not claim Docker or browser success based only on the existence of the workflow file.

## Source reuse

Original repositories remain separate. Before copying any existing code, verify exact source commit, copyright, licence, upstream provenance and dependency compatibility. Track copied/modified files and notices. New hackathon-specific work should be clearly distinguishable from pre-existing foundations.
