# Call-Order Source Review Adjudication

First-party Claude Sonnet 5.5 returns PASS for product 217ed9434b66c9638b32db43997a8029385f8025, with public inputs verified against engineering dd3418822c45f333461d6c013135aef1fd0c5fbd. The 81,683-byte packet has SHA256 d9d4e9a3fa8325fde5ceb46525da8455f369574986305779a9b514f48146b5e6. The recheck costs USD 0.144264 and takes 21.916 seconds. It starts zero native Codex contexts.

The raw-call-order correction fixes the request-changes finding. Reverse activity arrivals preserve question/done attribution, response groups and together flags for both separate and shared groups. The stale-turn lower bound, fresh creation before parent UI activity, distinct per-dispatch turns and multiple follow-ups remain supported.

The remaining observation concerns test clarity: a usage helper defaults to a synthetic turn identifier. This is not a product correctness defect. The same branch will make the stale-turn case's usage identifier explicit, with a focused check and proof that the accepted product owner is byte-identical. No follow-up count cap is assumed. Native acceptance still requires the separately released pair.

The public result omits session identifiers; its hash identifies the complete local receipt.
