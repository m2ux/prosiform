# § Instructions

Run `pf` with no arguments, then follow the guidance it prints. Follow the Routing section next.

# Routing

## Route

Read the [route](#route-1) and [the empty result](#empty).

The example link is `[the route](#route-1)`.

```mermaid
flowchart LR
  Route[Route]
  click Route "#route-1"
```

# Structured data

## route

```json
{"drop":false,"retries":2,"limit":1.2345678901234567890123456789,"budget":6.02214076e+23,"thresholds":[null,true,"2",2],"details":{"0":"Quoted numeric key","":"UTF-8 \u00b7 Qu\u00e9bec"},"message":"## This is data\n[A literal destination](missing.md)\n```\n"}
```

## empty

```json
{}
```
