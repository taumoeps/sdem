# Clinic appointments — a made-up design without BIAN (SDEM 0.22)

**Everything here is synthetic.** The clinic, its people, systems and identifiers are invented; no real organisation's
architecture is described. The links between layers were approved by a made-up architect (`jane.architect`), with made-up
evidence (`CLINIC-DESIGN.md`).

A community clinic lets patients book, change and cancel outpatient appointments online, reminds them the day before, and
checks them in on arrival. The design is in SDEM's core layers, with no BIAN service domain layer — it shows SDEM working
outside banking:

| Layer | Records |
|---|---|
| A1 Business (25) | the Outpatient care, Appointment management and Patient registration capabilities; the *Book and attend an appointment* value stream and its three stages; five processes; the clinic, the patient, the front desk; receptionist and clinician roles; the online booking and reminder services; three business objects; two events; the booking portal channel |
| A2 Data (10) | the Scheduling and Patient data domains; the `patient`, `appointment`, `schedule_slot` and `reminder` entities, with owners and classified fields |
| A3 Application (13) | the booking portal, scheduling service, notification service and patient registry; their services, the slot allocation function, the Booking API and three of its operations, the *appointment booked* event |
| A4 Technology (21) | a cloud region, its zones (from `sdem new --hosting cloud`), the application, database and edge nodes, the container runtime, database and message queue, the text message gateway, the public HTTPS endpoint, production, four deployments and their images |

39 approved links join the layers — 8 proposed by SDEM's rules from the records (`deployed_on`, `deployed_as`) and approved,
31 stated by the architect with `sdem connect`, each with the evidence its type requires: processes, actors and roles
*served by* application services, a process *automated by* a function, business services and an interface *realised by*
the applications, business objects *mapped to* data entities, the data *accessed by* the applications (read or write
stated) and *stored in* the database, the images components are *built as*, the API *exposed through* the edge gateway.

`sdem status` gives each verdict apart (CPL-21): integrity, conformance, completeness and maturity are met; there is no
security architecture; and it is **not ready to approve** — its five recorded change events wait for a person to plan
them (`sdem work plan`). A complete, well-formed design is not yet an approved one.

Every record reaches every other layer (MID-05) — the business reaches the data its applications use through FT-16.

Start a workspace from it:

    sdem new --workspace workspaces/clinic --person <you> --example clinic-appointments
