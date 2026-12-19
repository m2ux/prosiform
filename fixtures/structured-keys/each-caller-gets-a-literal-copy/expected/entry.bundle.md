# § Instructions

Run `pf` with no arguments, then follow the guidance it prints. Follow the Entry section next.

# Entry

## First caller

[Route](#reviewrouting).

The [shared route](#route-3) belongs in the reusable data section.

### route

#### review/routing

```json
{"cap":1.234567890123456789,"enabled":true,"$ref":"https://example.invalid/schema","message":"## A heading in the data\n[A link in the data](missing.md)\n```\n"}
```

### Route

This authored heading has the selected key's label.

## Second caller

[Route](#reviewrouting-1).

[Heading-like key](#valuesyaml).

[Blank key](#blank).

[Appendix](#part "appendix").

### route

#### review/routing

```json
{"cap":1.234567890123456789,"enabled":true,"$ref":"https://example.invalid/schema","message":"## A heading in the data\n[A link in the data](missing.md)\n```\n"}
```

### Report \[alpha\](missing.md)

#### values.yaml

```json
null
```

### Empty key

#### blank

```json
[false,2]
```

### Appendix

#### Part

[Details](#appendix-1).

##### body

###### appendix

```json
"Nested copy data."
```

# Structured data

## route

```json
{"cap":1.234567890123456789,"enabled":true,"$ref":"https://example.invalid/schema","message":"## A heading in the data\n[A link in the data](missing.md)\n```\n"}
```
