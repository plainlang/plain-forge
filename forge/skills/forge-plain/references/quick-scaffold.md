# Quick scaffold

Writes an empty project skeleton. It writes no concepts, no functional specs and no test plain files, and it does not run `plain-healthcheck`.

1. Ask in one message, with a default for each:
   - Project name and a one-line description.
   - Language and framework.
   - Project kind: CLI, web app, API, library, other.
   - Unit-test framework. Default: the standard one for the language.
   - Whether conformance testing is on.
   - With conformance on, whether a prepare-environment script is wanted. Default: yes when dependencies must be installed.
2. Write `template/stack.plain`, an import module:
   - `***implementation reqs***`: language and version, framework, dependency manager, project kind, and the `:UnitTests:` framework and run command.
   - `***test reqs***`, only with conformance on: the `:ConformanceTests:` framework and run command, and that the tests are implemented and executed, never skipped.
   - No `***definitions***` and no `required_concepts`. Use only predefined concepts.
3. Write `<project>.plain` at the project root with frontmatter only and no section:

   ```yaml
   ---
   description: <one-line project description>
   imports:
     - stack
   ---
   ```

4. Generate the scripts with `implement-test-scripts`: the unit-test script always, the conformance and prepare-environment scripts only as chosen in step 1.
5. Write `config.yaml` with `init-config-file`.
6. Tell the user which files were written, that functionality is added with `add-feature`, and that the project is not validated until `plain-healthcheck` runs.
