# Contributing to Claw-Anything

Thanks for your interest! This is a lightweight contribution guide. For larger changes, please open an issue first to discuss.

## Development setup

```bash
git clone <your fork url>
cd claw-anything
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[mock,sandbox,dev]"
cp config.example.yaml config.yaml   # then fill in your API key
```

## Running the test suite

```bash
pytest tests/
```

## Running the demo task end-to-end

```bash
claw-anything build-image
claw-anything run --task examples/ready_to_run/T001_demo --config config.yaml
```

## Code style

- Python 3.11+, type hints encouraged on new public APIs
- Match the surrounding style; prefer small, focused PRs
- Don't add dependencies without discussion in an issue

## What changes are welcome

- New mock services in `mock_services/` (FastAPI, follow `_base.py` patterns)
- New seed tasks in `examples/seed_tasks/`
- New persona templates in `examples/personas/`
- Bug fixes and docs improvements
- New evaluation/grading dimensions in `src/claw_anything/graders/`

## Pull request checklist

- [ ] `pytest tests/` passes locally
- [ ] `claw-anything --help` still lists the expected commands
- [ ] No secrets, API keys, or personally-identifying example data
- [ ] If you added a new CLI subcommand, update both READMEs

## License

By contributing you agree that your contributions are licensed under the MIT License.
