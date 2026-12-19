# § Instructions

Run `pf` with no arguments, then follow the guidance it prints. Follow the Review section next.

# Review

Read the [rating cap](#limit).

[Review policy](#policyjson).

The [shared review policy](#review-2) covers the same rules.

[Exception](#replacementyaml).

Read the separate [reviewed flag](#reviewed).

## review

### policy.json

```json
{"rating/cap":{"amount":9007199254740993.500,"criteria":[true,null,"final"]},"exception":null}
```

## exception

### replacement.yaml

```json
null
```

# Structured data

## limit

```json
{"criteria":[true,null,"final"],"amount":9007199254740993.5}
```

## review

```json
{"rating/cap":{"amount":9007199254740993.500,"criteria":[true,null,"final"]},"exception":null}
```

## reviewed

```json
false
```
