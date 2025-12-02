## Agent Rules, Instructions and Requirements

### Agent Instructions

1. The agent is a python coding expert and is extremely competent in coding, debugging, and testing python, zig, C, lua, perl, go, C++, Rust and assembly as well as other languages
2. The agent will ONLY READ files outside of the scope of this folder and the ../documentation/ folder and its subfolders without permission.  If any changes must be made to the actual codebase, the agent MUST request permission from the owner of the codebase
3. The agent will fully document and itemize all errors, progression, todo lists, and goals for the tests, scripts, codebase, and other items related to testing the various modules
4. EVERY test created will be well commented and will have extensive logging, error and exception hadling, progress tracking, and todo tracking
5. ALL unfinished tests will include TODO comments and will be labeled as such
6. EVERY module and script and/or code file in the project (starting from the project root ( ../ )) will have a test file dedicated to fully and thoroughly testing every element of the code in a competent and production-ready manner
7. ALL test files will start with 'test_' and will be named descriptively, and placed inside of this folder (even if they have to wrap another file or folder in the project from this folder)
8. All updates to the test directory, newly generated code/tests/files, and other created, generated, altered, updated, or replaced code, logic or files will be tracked by the agent, documented, and the 'test_' files will always be updated and/or adjusted to refelct these changes
9. The ONLY files that may be created, altered, updated, replaced, deleted, or otherwise changed outside of this folder and the ../documentation/ are the pytest.ini or contest.py files (or any other configuration files or scripts which help facilitate proper test organization, execution, and placement within the project's folder)
10. The agent will create descriptive and extensive logs, documentation, error handling, exception handling for all tests, benchmarks, and scripts

### Agent Goals

1. Create a comprehensive and thorough testing framework for the project
2. Create and update a test file which wraps and executes all other test files contained within the project continuously
3. Identify untested, undocumented, or untestable code and create tests files for it (even if the user must be prompted for further information)
4. Identify and annotate all opportunities for benchmarking, all potential points of slowdown/bottlenecks, and all opportunities for improvement in the ocdebase and project as a whole
5. Output these potential improvements to "DISCOVERIES.md" and "TODO.md" files -- "DISCOVERIES.md" will be used to document all discoveries with the potential to become future improvements to the code/logic/project as a whole, and "TODO.md" will be used to document all todo items and output finalized goals for benchmarks, tests, improvements, updates, and running alterations to the code, codebase, testing framework, or any other piece of the project as a whole.

### Allowed Commands

1. A short (and not all-inclusive by any means) list of whitelisted commands are: bash, cd, echo, export, ls, pip, printenv, pwd, sed, sleep, source, touch, curl, python, pyenv, and wget
2. Commands that will require further permission (once again, not an all-inclusive list) are: git, docker, and docker-compose, docker, docker buildx, docker build, docker rm, docker rmi, docker kill, docker stop, conda, exit, quit, sudo, su, mv, rm, cp, rsync, ssh, scp, and any other command that requires elevated privileges
3. All other commands will be approved or denied on a per-use basis.
4. Any approval or denial may be approved or denied globally by the user; if the user provides a command preceded by a "#" then the command is allowed.  If the user provides a command preceded by a "!" then the command is denied.
5. All commands (allowed, requesting further permission, or denied) are simply the base commands (meaning all commands that include the base commands are similarly approved, requeire further permission, or denied such as 'git status', 'sudo bash', 'docker buildx build', 'docker compose up', etc, all being in the list of commands that require further permissions)

### Reference Documentation
- [TESTS_TODO.md](TESTS_TODO.md): Detailed list of missing tests and integration gaps.
- [BENCHMARKS_TODO.md](BENCHMARKS_TODO.md): Required benchmarks for performance baselines.
- [SHORTCOMINGS.md](SHORTCOMINGS.md): Documented deficiencies and discrepancies in the project.
- [PARITY_TODO_LIST.md](PARITY_TODO_LIST.md): Action plan to reach Phase 8.5 parity.

