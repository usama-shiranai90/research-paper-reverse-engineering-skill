# Context packet schema

Target at most 1,500 words. Prefer tables and links over narrative.

```markdown
# Context: <paper id>
Updated: <ISO-8601 timestamp>

## Objective
<one measurable sentence>

## Active claim
- ID and tier
- Exact claim
- Paper source
- Current status

## Evidence map
| artifact | supports | freshness | notes |

## Decisions
| id | decision | reason | source/run |

## Assumptions and uncertainties
| id | assumption/question | leverage | resolution path |

## Constraints
- compute, time, data, licenses, safety gates

## Next action
<one action, expected artifact, verifier, and stop condition>
```

Exclude raw logs, copied paper sections, full code, stale alternatives, and conclusions without artifact links.
