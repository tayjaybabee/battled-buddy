# Serial Protocol

The Arduino sketch expects one line per update in this format:

```text
percentage,charging
```

Examples:

```text
73,1
12,0
100,1
```

Rules:

- `percentage` must be an integer from `0` to `100`
- `charging` must be `1` for charging or `0` for not charging
- lines are newline-delimited

The current Arduino sketch also tolerates a line containing only the numeric
percentage, but the packaged Python app always emits the full two-field format.
