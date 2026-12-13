# Industry and stakeholder findings

## 0. How to read this document (evidence status)
The brief allows realistic stakeholder requirements when real ones cannot be obtained. Here is exactly what this document is built from:

| Part | Basis | Status |
|---|---|---|
| A. Desk research | Public articles and guides (listed with sources) | Done. Figures are indicative, because most sources are vendor or law-firm blogs. |
| B. How change and evidence work on a typical site | General construction practice (standard contract forms, usual site roles) | Written from domain knowledge. **Not verified by an interview.** |
| C. Stakeholder needs and derived requirements | Parts A and B | Proxy requirements. Each is marked with how it should be validated. |
| D. Interview plan | Questionnaire and consent text | Ready to run. |
| E. Field notes | Real interviews | **Empty on purpose.** Nothing in this file is presented as a real interview or quote. |

If real interviews happen, section E is filled in and any proxy requirement that a real person contradicts is changed in `SRS.md` and noted in section F.

## A. Desk research
| Finding | Source | How it shaped SiteProof |
|---|---|---|
| A change order records an agreement to add or remove work or to change design, schedule or price. Record keeping and a change log matter for audits and disputes. | Smartsheet, "What Is a Change Order in Construction?" | Change orders carry description, cost impact and a permanent decision trail (FR4, FR7). |
| Weak documentation, more than the change itself, is what turns a change into a dispute; photos and written direction should be attached from the moment of discovery. | Fieldwire, change order management | Photos can be attached to a change order right after it is proposed (FR3). |
| Suggested photo habit: before, progress and completed photos, plus written approval. | Timemark, photo documentation for change order disputes | "Taken at" time and a note on every photo; PDF groups photos under their work item or change (FR3, FR10). |
| Tag photos with specific identifiers (foundation, rebar, change order) and avoid vague labels. | CompanyCam, contractor guide | A photo must be linked to a work item or change order and needs a note saying what it shows (BR5). |
| "If it is not documented, it is difficult to prove"; records made in real time carry the most weight. | Andrews Myers, construction disputes (law firm) | Server records the upload time separately from the claimed photo time (FR3b). |
| Log changes immediately and in detail. | Procore, change dispute resolution | One-screen upload and one-screen change proposal (NFR5). |
| Widely quoted figures: about 70% of disputes tied to poor documentation (FMI, via Rhumbix); average US dispute about $60.1M and 12.5 months (Arcadis 2025, via CompanyCam). | Vendor blogs. **Check the original reports before quoting.** | Motivation only. Not used as a requirement. |

URLs: matterport.com/blog/construction-change-order-management, fieldwire.com/blog/construction-change-order-management-software, timemark.com/blog/photo-documentation-for-change-order-disputes, companycam.com/resources/blog/construction-photo-documentation-a-contractors-guide-to-protecting-your-work, procore.com/library/detailed-change-dispute-resolution, smartsheet.com/content/construction-change-order-form-101, rhumbix.com/blog/how-to-track-tm-work-construction.

## B. How the real process usually works (domain background)
This is general practice on a building project with a main contractor, a design/supervision consultant and a client. Names differ between countries and contracts.

1. **Work is broken into items** that are inspected before the next trade covers them (rebar before concrete, conduit before drywall). The inspection photo is often the only proof of what is now hidden. This is why work items are the anchor for evidence.
2. **A change starts on site**: a clash between services and structure, a client request, a site condition that differs from the drawings. The contractor tells the consultant, usually by phone or chat first and on paper later.
3. **The consultant gives a technical view**; the **client decides on cost and time**. Two parties, in that order, which is the two-step flow in SiteProof.
4. **Notice periods matter.** Standard contract forms (the FIDIC family is the common example) put a time limit, often in the order of 28 days, on giving notice of a claim after becoming aware of the event. A contractor who cannot show *when* he noticed a problem can lose the claim. *Verify the exact clause and period against the contract form you cite.* This is the reason the system keeps a server-side upload time that the user cannot edit.
5. **Verbal instructions** are common and later denied or remembered differently. The cure is to put the instruction in writing at once, with the photo, and have the other side answer in the same place.
6. **At review time** (progress payment, handover, claim) someone has to assemble photos, instructions and approvals into one bundle. Today that is done by hand from several chat archives. This is the PDF report.
7. **Photos show people** (workers, passers-by). Data protection law applies to identifiable people (in Turkey, KVKK; in the EU, GDPR). Access control and retention need a decision by the project.

## C. Stakeholder needs and derived requirements
"Validate by" says what would confirm or change the item.

| # | Stakeholder | Need (our wording) | Requirement it produced | Validate by |
|---|---|---|---|---|
| S1 | Contractor | Record proof in seconds, standing on site with one hand free. | Camera opens directly on phones; time prefilled; GPS by one button; one form (NFR5, FR11) | Time a real first upload with a site engineer |
| S2 | Contractor | Signal is poor in basements and during early works. | GPS optional; capture without signal is a known gap (FR17, Future) | Ask how often the site is offline |
| S3 | Contractor | Prove *when* a problem was noticed and *who* was told. | Server upload time kept; notification and decision tied to a named user (FR3b, FR6, FR7) | Check against the notice clause of a real contract |
| S4 | Contractor | Not to be blamed for an approval that only happened verbally. | Approval is only valid when recorded; both approvals are stored with role and time (FR5, BR4) | Interview |
| S5 | Consultant | See the photo that belongs to the exact issue, not a thread of chat messages. | Photos attach to the change order; change page lists photos next to the description (FR3, UC5) | Interview |
| S6 | Consultant | Reject with a reason, and have that reason visible to everybody. | Rejection needs a written reason and appears in history and PDF (FR5, FR10) | Interview |
| S7 | Consultant | Add their own inspection photos. | Consultant can upload evidence (FR3, section 6 of SRS) | Interview |
| S8 | Owner | Decide on cost only after the technical review. | Owner stage opens only after consultant approval (BR2) | Interview |
| S9 | Owner | See the cost impact and the history without visiting site. | Cost impact on every change; dashboard shows items waiting for the owner; read access to all records (FR4, FR12) | Interview |
| S10 | Owner / reviewer | A record that the contractor could not have edited afterwards. | Immutable evidence and decisions, hash-chained history, photo fingerprint (FR8, FR9, NFR2) | Ask a claims consultant what a record needs to be credible |
| S11 | All | A report they can print or send to a reviewer. | PDF with evidence, decisions, chronology and integrity result (FR10) | Show draft report to a reviewer |
| S12 | All | Not to depend on one person's phone. | Shared server-side record (the core idea) | n/a |
| S13 | Project (indirect) | Care with personal data in photos. | Login required for every record and photo; retention is a project decision (NFR10, R6) | Legal review before real use |

### Conflicts between stakeholders and how they were settled
- **Speed vs. completeness (S1 vs S5).** The contractor wants fewer fields, the consultant wants a clear note. Settled: only a note of 5 characters is required, GPS is optional, everything else is prefilled.
- **Correcting mistakes vs. immutability (S1 vs S10).** A contractor will sometimes upload the wrong photo. Settled: nothing is edited or deleted; a new photo with a note is added (BR3). This is the cost of a trustworthy record and it is stated in the user guide.
- **Visibility (A4).** The contractor might prefer that the owner not see every photo. Settled for v1: everyone sees everything on the one project, because a shared record is the point. Needs the project's agreement.

## D. Interview plan (30 minutes each; ask permission before taking notes)
Talk to a site engineer or foreman (contractor), a project engineer (consultant), and a client representative (owner). A claims or contracts person would be a valuable fourth.
1. Walk me through the last change on your site. Who asked, who approved, how did you find out?
2. Where do photos live today (phones, WhatsApp, e-mail, cloud)? How long to find one from three months ago?
3. Has anyone disputed a change or its cost? What evidence did you wish you had?
4. What does a photo need to be useful (date, place, activity, who took it)?
5. Who may approve what? Is a verbal approval ever accepted?
6. What would make you use a new tool with gloves on and bad signal?
7. What should a review report look like?
8. How long do you have to give notice of a change or claim, and how do you prove the date?

**Permission wording:** "We are students building a course project. May we interview you for 30 minutes and take notes? We will not record audio or video or take photos without your written OK, and we will anonymise names and company."

## E. Field notes (fill in after real interviews)
| Date | Organisation / role (anonymised) | What they said (paraphrase) | Requirement it created or changed |
|---|---|---|---|
| | | | |

## F. Assumptions to confirm on the first visit
1. Two-stage approval (consultant, then owner) matches the project's contract.
2. Phone-first capture is right; some people may prefer a tablet.
3. Optional GPS is acceptable; some will want it mandatory.
4. Everybody may see everything.
5. In-app notification is enough for a first version; e-mail may be expected.
