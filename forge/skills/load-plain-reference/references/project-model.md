# ***plain project model

Use this reference for project structure and language features not owned by a section-specific
authoring rule.

## Source-of-truth model

`.plain` files are the source of truth. They describe observable behavior, implementation choices,
and testing requirements. The regeneration engine produces generated implementation and test artifacts from
those specifications.

## Typical repository structure

```text
*.plain                  # Root specification modules
template/*.plain         # Reusable import modules
tests/<module>/<func-id>.plain   # Test plain files, one per functionality (conventional location)
resources/               # Linked text artifacts such as schemas and fixtures
plain_modules/           # Generated output, one directory per module
  <module>/code/         #   implementation and unit tests
  <module>/tests/        #   conformance tests, one folder per functionality, one test per scenario
test_scripts/            # Unit, environment-preparation, and conformance runners
config.yaml              # regeneration engine configuration
```

The exact template directory can be configured. Follow the module and linked-resource rules for
what these directories may contain and how a spec refers to them.

## Template inclusion

In addition to frontmatter `import`, ***plain supports parameterized template inclusion:

```plain
{% include "python-console-app-template.plain", main_executable_file_name: "my_app.py" %}
```

Parameters are key-value pairs. Templates access them with `{{ variable_name }}`. Only variable
substitution is supported; conditionals, loops, and other Liquid features are not available.
