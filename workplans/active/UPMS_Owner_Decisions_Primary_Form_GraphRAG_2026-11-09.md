# UPMS Owner Decisions on the Primary Form and GraphRAG, 9 November 2026

9 November 2026 · clarified and recommended by the product owner (Sam) · dispositions by Claude (AI, Opus 5.5) under the delegated authority of D-147 · owner decision record

The owner clarified D-156 (`UPMS_Owner_Decisions_First_Hand_Form_Graph_Route_2026-11-09.md`): "what I meant was 'first-hand' with respect to the two forms. Since we have two copies, we have to decide which is a derivation of which … the 'first-hand' here does not mean a 'first-hand' in the information context, which can again be more layers of relay. Yes, only a confirmed 'first-hand' from a direct author, LLM or a human, fits the broader meaning of the word." They added: "I heard GraphRAG may fit our application well, so take that as another idea to explore down the line."

This record changes no text and ratifies nothing. It refines D-156 and D-157 for the later revisions they direct.

## Decisions

| ID | Decision | Basis |
| --- | --- | --- |
| **D-158** | **D-156's "first-hand form" is named the primary form, and its meaning is the direction of derivation between a record's two forms.** <ul><li>A record that has both a text form and a structured form names its **primary form**. The other form is **derived** from it: a verbalization of a primary structure, or an interpretation of a primary text. The direction is a fact about how the record was made. It is recorded, never inferred, and never reversed.</li><li>The primary form says nothing about **information provenance**: whether the content was observed, reported, quoted or relayed through further hands. Source classes, attribution and modality (`quoted`, `reported` and the rest) carry that, as they do now.</li><li>A structured form is primary only when its **direct author**, human or agent, wrote it in that form.</li><li>When the author of a text **confirms** a structuring of it (core §5.2: `confirm_interpretation`, accepted only from the speaker), the structure becomes an author-confirmed statement, with the confirmation's attribution. The text stays primary, since the structure was derived from it. A confirmation by anyone else is not an author's confirmation.</li></ul> | It avoids one word meaning two things: D1 uses provenance and attribution for relay, and core §5.2 keeps interpretation and confirmation as separate attributed acts (D1 Definition 2.3). |
| **D-159** | **GraphRAG is an idea to explore after the graph route of D-157, mapped onto machinery the design already plans.** <ul><li>Its **entity graph** corresponds to entity bindings and structured statements (Slice 3). Edges a model extracts are interpretations: they may propose candidates, but never act as exact routes or support absence (D1 F-43, F-44).</li><li>Its **community summaries** correspond to hubs and consolidated narratives (Slice 4). They are derived, cite their sources, and are labeled orientation where they carry no citation.</li><li>Its use case is **global questions** across a project ("what are the open themes"), which exact and similarity routes answer poorly.</li><li>It is evaluated by the retrieval bench on a set of global questions, against hubs without community detection, and adopted only if it wins under D-155. It is never a precondition for the exact graph route of D-157.</li></ul> | The owner's recommendation. GraphRAG's parts are model-built and lossy, so they inherit the rules for interpretations and hubs; its benefit is measured, not assumed. |

## Unchanged

- D-156 stands, read with D-158's terms. D-157 stands, with D-159 added as a later exploration.
- D1 1.20, D2 1.11, core 6.26 with its annexes, and D4 0.38 with evidence 1.40 remain accepted-current; the retrieval drafts under review are unchanged.
- Owner decisions D-1 to D-157 are otherwise unchanged.
