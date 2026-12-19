# Literal placement and data scope verification

Compiler revision 8b3f614459148c8d7e449175406fa6dd5e760322 incorporates the verified W01 merge, 25178edc7a880aa4c5f60e31c462657e9a922159.

## T1. Caller placement

The independent replay and corpus verified that separate callers link to their own literal contributions. Repeated inline and reusable links to the same selection reached distinct inline destinations and one reusable destination. The corpus checked nested placement, colliding leaf names and empty keys.

## T2. Literal coverage

The replay parsed the generated fences as JSON, matched the selected object and its types, and verified that strings containing a heading, link, fence and JSON Schema reference remained literal. A bounded-output run refused the oversized bundle. A separate depth failure preserved the prior output in both compilation modes.

## T3. Scope and handoff

The replay checked that scoped entry permissions reached a dispatched child and grandchild and that the lifted brief retained its writer's declaration. The named copy could read its own declaration. A second copy and a dispatched child failed where the relevant writer lacked permission. Entry choices offered the alternative that granted the child access. Invalid lexical walks failed at the child even when another route reached the same file. A deferred Markdown target started a fresh run. Direct attempts to dispatch or defer a data value failed. The independent checks ran in check mode and normal builds.
