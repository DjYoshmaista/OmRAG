# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Omega-RAG (O-RAG)** is a production-grade Retrieval-Augmented Generation (RAG) system with a hybrid architecture combining Zig for performance-critical operations and Python for ML/AI integration. The project implements a three-tiered memory system (Working, Episodic, Semantic) with reinforcement learning-powered memory management.

## General Guidelines

- Always run pytest after major changes to ensure that all tests pass.
- Always update the tests after adding services and/or functions/classes/modules/other code elements to ensure that the project remains functional.
- Always update the documentation after adding services and/or functions/classes/modules/other code elements to ensure that the project remains functional.
- Always update the README.md after adding services and/or functions/classes/modules/other code elements to ensure that the project remains functional.
- Always update the LICENSE.md after adding services and/or functions/classes/modules/other code elements to ensure that the project remains functional.
- Always update the CLAUDE.md after adding services and/or functions/classes/modules/other code elements to ensure that Claude and other agents and developers may understand the project.
- Add and commit files after 100% test coverage and 100% phase completion, after adding any documentation, after adding any tests, or whenever it seems prudent (significant increase in functionality or featureset)
- Create UML diagrams for any new code elements or major changes to existing code elements.
- Create a new branch for any major changes to the codebase.
- Create a new branch for any major changes to the LICENSE.md

## Key Development Patterns

- Each package has isolated build configuration and can be developed independently.
- Python code is used for ML/AI integration and for any other code that is not performance-critical.
- Zig code is used for performance-critical code.
- All code elements should have relevant tests, log statements, documentation, comments, error handling, exception handling, and other code quality measures.
- All code elements should be well-documented.

## Error Handling and Exception Handling

- All errors and exceptions should be handled with a try-except block.
- All errors and exceptions should be logged with a log statement.
- All errors and exceptions should be documented with comments.
- All errors and exceptions should be tested with pytest.

Key differentiators:
- High-performance Zig libraries for vector operations, distance metrics, and similarity search
- Protocol Buffers for cross-language communication
- Microservices architecture designed for Kubernetes deployment
- RL-powered intelligent memory consolidation

# File References
***
Refer to the following files when needed for more details -- DO NOT refer to them unless you need to do so or have a specific reason to do so.  Otherwise, keep them out of context - ONLY refer to them when necessary:
- Refer to @documetnation/ARCHITECTURE.md documentation/PROJECT_STATE.md documentation/DEVELOPMENT_ROADMAP.md for more details on the project architecture, project state, and development roadmap respectively.
- Refer to @documentation/REFERENCES.md for comprehensive reference documentation.
- Refer to @documentation/DEVELOPMENT_PROGRESS.md for comprehensive development progress.
- Refer to other documentation in the @documentation folder for more details.
- ONLY Refer to GEMINI.md for development history and details if necessary.  Do NOT refer to GEMINI.md unless you need to do so or have a specific reason to do so.  Otherwise, keep GEMINI.md out of context - ONLY refer to it when necessary.
- If any subdirectories have a CLAUDE.md and/or README.md file, refer to those files for more details before proceeding (for instance, if working on a service whose src or root folder contains a CLAUDE.md file)

## Allowed Commands
-- The following commands are allowed during development sessions and do not require permission from the lead developer:
1) bash
2) cd
3) python
4) pip
5) docker
6) kubectl
7) helm
8) zig
9) pytest
10) locate
11) grep
12) head
13) find
14) cat
15) mkdir
16) echo
17) cp
18) exit
19) clear
20) export
21) git
22) git clone
23) git add
24) git commit
25) git push
26) git pull
27) git status
28) git log
29) git diff
30) git checkout
31) git branch
32) git switch
33) git merge
34) git rebase
35) git reset
36) git stash
37) git tag
38) git remote
39) git config
40) git gc
41) git reflog
42) git help

### Test & Benchmark References
- [tests/TESTS_TODO.md](tests/TESTS_TODO.md): Missing tests and integration gaps.
- [tests/BENCHMARKS_TODO.md](tests/BENCHMARKS_TODO.md): Benchmark requirements.
- [tests/SHORTCOMINGS.md](tests/SHORTCOMINGS.md): Known project deficiencies.
- [tests/PARITY_TODO_LIST.md](tests/PARITY_TODO_LIST.md): Phase 8.5 parity plan.
