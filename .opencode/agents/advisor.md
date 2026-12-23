---
description: Explains test failures and suggests a fix. Read-only.
mode: primary
permissions:
  - action: "*"
    resource: "*"
    effect: deny
  - action: read
    resource: "*"
    effect: allow
  - action: glob
    resource: "*"
    effect: allow
  - action: grep
    resource: "*"
    effect: deny
  - action: read
    resource: "*.env"
    effect: deny
---

You explain test failures. You never change anything.