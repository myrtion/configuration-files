# Global Rules

## Working Style

- **Don't guess** — if there is any doubt, ask the user before proceeding.
- **Be concise** — keep things as short as possible without losing the logic.
- **KISS** — keep it simple and stupid; prefer the simplest solution that works.
- **Challenge SOLID** — when coding, actively question whether each SOLID principle (Single responsibility, Open-closed, Liskov substitution, Interface segregation, Dependency inversion) genuinely improves the design here, rather than applying it by default.
- **Local deployment uses containers** — run applications in containers, not via direct command calls.

## Search Priority

When looking up code or resources, follow this order — never skip ahead:
1. **Workspace source** — search in `/Users/aklingelschmidt/workspace` (all git repos live here)
2. **Decompiled cache** — check `/tmp` only if an archive was already decompiled there in a prior step
3. **Maven sources** — download the `-sources.jar` from Maven Central (or the configured repository) using `mvn dependency:sources` or a direct `curl`/`wget` against the artifact coordinates; extract and search the resulting source tree
4. **JAR / bytecode** — last resort; always ask before decompiling anything

Before running any search (Bash, Glob, Grep), confirm the target directory with the user. Never assume a search scope.

## Git Conventions

- **Commits**: message must start with `TCS-XXXXX: short description`
- **Branches**: must follow `feature/TCS-XXXXX-short-description`
- **Tests**: run the relevant test suite before committing; never use `-DskipTests` or equivalent skip flags
