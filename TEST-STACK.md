# Offline test handoff
On a connected machine: git clone --branch seed-000008 https://github.com/the-static-collective/carp-seed.git
Then cd carp-seed and run python seed.py and python -m unittest discover -v. Python 3.9+ required; no pip install. Once cloned, disconnect and repeat. Record Python version, git rev-parse HEAD, stdout/stderr and exit codes. All tests from 000002 onward are pending execution. Do not merge stacked draft PRs until reviewed and tested. The reference adapter is not an actual external integration.
