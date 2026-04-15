# Knowledge Base Index

> **Always read the relevant KB file before answering.** Do NOT rely on general knowledge alone.
> Use `search_knowledge_base` tool to retrieve topic files.

## KB Index

Root: `./kb`

```
[common-ai-agent-tools-research-compilation]:{agent-tools-research.md}
[architecture-guidelines]:{architecture.md}
[code-guidelines]:{code-guidelines.md}
[m-a-f-treino-avanc-ado-intensificac-a-o-2]:{maf-2_m.a.f.-treino-avanc-ado-(intensificac-a-o-2).md}
[m-a-f-treino-home-acumulac-a-o-3]:{maf-3_m.a.f.-treino-home-(acumulac-a-o-3).md}
[m-a-f-treino-avanc-ado-intensificac-a-o-4]:{maf-4_m.a.f.-treino-avanc-ado-(intensificac-a-o-4).md}
[m-a-f-treino-em-casa-intensificac-a-o-4]:{maf-4_m.a.f.-treino-em-casa-(intensificac-a-o-4).md}
[m-a-f-treino-iniciante-intensificac-a-o-4]:{maf-4_m.a.f.-treino-iniciante-(intensificac-a-o-4).md}
[m-a-f-treino-avanc-ado-acumulac-a-o-5]:{maf-5_m.a.f.-treino-avanc-ado-(acumulac-a-o-5).md}
[m-a-f-treino-home-acumulac-a-o-5]:{maf-5_m.a.f.-treino-home-(acumulac-a-o-5).md}
[m-a-f-treino-iniciante-acumulac-a-o-5]:{maf-5_m.a.f.-treino-iniciante-(acumulac-a-o-5).md}
[m-a-f-treino-avanc-ado-intensificac-a-o-6]:{maf-6_m.a.f.-treino-avanc-ado-(intensificac-a-o-6).md}
[m-a-f-treino-em-casa-intensificac-a-o-6]:{maf-6_m.a.f.-treino-em-casa-(intensificac-a-o-6).md}
[m-a-f-treino-iniciante-intensificac-a-o-6]:{maf-6_m.a.f.-treino-iniciante-(intensificac-a-o-6).md}
[m-a-f-treino-avanc-ado-acumulac-a-o-7]:{maf-7_m.a.f.-treino-avanc-ado-(acumulac-a-o-7).md}
[m-a-f-treino-em-casa-acumulac-a-o-7]:{maf-7_m.a.f.-treino-em-casa-(acumulac-a-o-7).md}
[m-a-f-treino-iniciante-acumulac-a-o-7]:{maf-7_m.a.f.-treino-iniciante-(acumulac-a-o-7).md}
[lista-de-substituic-a-o-de-exerci-cios]:{maf-lista-de-substituic-a-o-de-exerci-cios.md}
[m-a-f-treino-avan-ado-acumula-o-1]:{maf-me-todo-m.a.f.-treino-avanc-ado-(acumulac-a-o-1).md}
[m-a-f-treino-em-casa-acumula-o-1]:{maf-me-todo-m.a.f.-treino-em-casa-(acumulac-a-o-1).md}
[m-a-f-treino-iniciante-acumula-o-1]:{maf-me-todo-m.a.f.-treino-iniciante-(acumulac-a-o-1).md}
[project-overview]:{project-overview.md}
[backend-tdd-workflow]:{tdd-workflow.md}
```

## Critical Rules

### Architecture

1. **Dependencies point inward** — outer layers depend on inner layers, never the reverse
2. **Application layer is FORBIDDEN from being accessed** by other layers
3. **Domain models have no external dependencies** — isolated from infrastructure
4. **Access database through repository interfaces** only, not directly from application services
5. **Reference other aggregates by ID only** — never by direct object reference

### Code Quality

1. **Constructor injection only** — no field injection, no service locators
2. **Inject interfaces, not implementations** — depend on abstractions
3. **Command-Query Separation** — functions either change state OR return data, not both
4. **Never swallow exceptions** — always log or re-throw
5. **Never log PII** — passwords, secrets, credit cards, emails, phone numbers

### TDD

1. **Domain Acceptance Tests use fakes**, not mocks — concrete in-memory implementations
2. **Each test = one business scenario** — named in business terms, not implementation terms
3. **≥ 90% line coverage** across all three layers (API, Domain, SPI)
4. **Replicate bugs first** — write failing test BEFORE fixing

### General

- **Fail fast** — validate inputs immediately at function entry
- **Immutable value objects** — use `val`, return new instances for changes
- **Atomic commits** — one logical change per commit, tests included
- **Use ubiquitous language** from the business domain, not technical jargon

## Not Yet in KB

- E2E testing / Cucumber journeys
- Frontend guidelines
- Project-specific guidelines








