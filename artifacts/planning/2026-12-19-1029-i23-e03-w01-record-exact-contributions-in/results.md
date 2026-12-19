# W01 ledger validation

Tested revision [47dd199cafd5](https://github.com/m2ux/prosiform/commit/47dd199cafd5e32af668ce305d3371b439f7d5b0), from `i23/e03/w01-record-exact-contributions-in` onto the `i23/e03/main` base at `9be7f2c72728`. The corpus uses the task checkout's installed `pf` through `PROSIFORM_BUILD`.

## T1 Exact contributions and applied pairs

AC1 and AC3 pass. [Structured ledger tests](https://github.com/m2ux/prosiform/blob/47dd199cafd5e32af668ce305d3371b439f7d5b0/src/tests/test_data_ledger.py) distinguish same-line identities, empty and slash keys, repeated inline and reusable placements inside copies, and child-only data. The tests observe an exact imported writer pair outranking a trial file swap while a different pointer uses that swap. The recorded paths, declaration and imports match their selected layers, and neither applied pair produces an unused warning.

The independent replay covered writer, configuration and trial receipts, two absent requested files sharing an effective key, and a YAML settings file selected as content with one source digest. The committed [same-line fixture](https://github.com/m2ux/prosiform/tree/47dd199cafd5e32af668ce305d3371b439f7d5b0/fixtures/structured-keys/one-line-has-two-key-identities) and [substituted-placeholder fixture](https://github.com/m2ux/prosiform/tree/47dd199cafd5e32af668ce305d3371b439f7d5b0/fixtures/structured-keys/a-substitution-records-both-paths) both passed.

## T2 Ledger versions and byte parity

AC2 passes. The focused ledger suite has 14 passing tests. Each build scenario compares the actual bytes from `pf -c --ledger` to the published bytes from `pf --ledger`. Child-only selections version the whole run as schema 2. Ordinary runs with unused data declarations use schema 1, and the independent replay confirmed byte parity with the epic base for that ordinary case.

The reader and the published schema refuse swapped version tags, an unknown version, extra fields, empty or typed pointer arrays, and inconsistent substitution scope. The reader and corpus checks also refuse missing source evidence and invalid requested/effective relationships. The unsupported-version corpus fixture identifies version 3 and carries the matching checksum.

## T3 Repository validation

AC1, AC2 and AC3 pass in the product, harness and corpus. The `make check` test phase passed 2,683 product tests. `make harness` passed 1,742 tests. With the committed task executable selected, `make corpus` passed 1,051 of 1,051 fixtures.

The quality gate completed across the initial `make check` phases and the exact-head continuation with `PROSIFORM_BUILD` set. Lock, lint, format, type, reachability, smoke, layout, tables, links, vocabulary, prose, invocation, conformance, independence and release checks all passed. The release check found no release tag at this task revision.
