---
id: "hidden-alpha-zero-draw-call-failure-mode"
title: "Hiding unused modular attachments by setting alpha to zero wastes GPU fill rate because en"
object_type: "claim"
status: "active"
statement: "Hiding unused modular attachments by setting alpha to zero wastes GPU fill rate because engines still draw zero-alpha images; detach or hide the slot attachment instead."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["m22"]
evidence:
  - atom: "m22"
    run: "modular-sprite-261203"
    source: "esotericsoftware-com-spine-slots"
    evidence_uri: "_evidence/modular-sprite-261203/sources/spine-slots-guide.txt"
    quote: "Setting the alpha to zero to make an attachment invisible is not an efficient way to hide the attachment. Most game toolkits spend the same effort drawing an image with zero alpha as they do drawing an image that can be seen."
link_types:
  - link_type: "supported-by"
    target_id: "esotericsoftware-com-spine-slots"
---

## Statement

Hiding unused modular attachments by setting alpha to zero wastes GPU fill rate because engines still draw zero-alpha images; detach or hide the slot attachment instead.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
