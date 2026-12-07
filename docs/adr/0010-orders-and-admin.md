# ADR 0010 — Orders and the admin order desk

- Status: accepted
- Date: 2026-12-07

## Context

The owner wants an admin area at `/admin` where they see customer orders with the customer's
details and the design from the designer, so they can produce the logo and ship it. A "My Studio"
page for customers comes next. Until now customers could design and get quotes, but could not
order.

Owner decisions (2026-12-07):
- no online payment: an order is a request; the shop confirms it and arranges payment;
- guest checkout is allowed: orders move to the account on sign-in, like designs;
- delivery: personal pickup or a Zásilkovna pickup point (free text, no carrier API). No courier.

## Decisions

**An order is a frozen snapshot** (`orders`, migration 0006). It stores:
- the design document and its revision;
- the colour;
- the price breakdown (from the same pricing service as quotes and prnter; the client sends no
  prices);
- total and currency, customer name, email, phone (E.164), delivery and note.

The live design may change later; production follows the snapshot.
- Checkout sends `expected_revision`, so a design changed in another tab is not ordered blindly
  (409).
- Empty designs, designs without a logo and out-of-stock sizes are rejected with field errors.
- Numbers come from a sequence (#1001…).

**Orders and their logos are business records.**
- `order_assets` pins the logo files (FK RESTRICT).
- Orders use `SET NULL` owner keys, not the cascading owner mixin.
- The retention purge and "delete my data" therefore keep orders and their logos (contract and
  accounting); they only lose the link to the session or account. The privacy page says so.
- No automatic order retention yet: the accounting period must be decided with the owner's
  accountant.

**Status workflow** (admin): new → confirmed → in production → dispatched (sent to the pickup
point or ready for pickup) → completed. Cancelling is possible until dispatch. Every other change
is refused (409). Every change is audited (`order.updated`), and the internal note content is
not copied into the audit log.

**Admin access is enforced by the API.**
- Every `/api/v1/admin/orders*` route needs `AdminPrincipal`. The router guard on `/admin` is
  UX only: non-admins (guests included) get the same 404 page as for an unknown URL, with the
  URL kept, so the admin area does not reveal itself. Admins sign in at `/admin/login`.
- Planned separate host `admin.prnt.cz` (`VITE_ADMIN_HOST`, build time): the same SPA serves
  only the admin tree at that host's root; the shop host then has no `/admin` routes at all.
  On the admin host non-admins are sent to its sign-in page. Cookies stay host-only, so shop
  and admin sessions are separate.
- Admins read logo files **only through an order that uses them**
  (`/admin/orders/{id}/assets/{asset_id}`), not through the customers' asset endpoint.

**Production view.**
- The design preview reuses the designer canvas in read-only mode, one canvas per decorated
  area.
- Each logo shows the area, method, size and offset in **mm**, rotation and the source pixels.
- It also shows the effective **DPI** at the ordered size, with a warning below 150.
- The original sanitized PNG can be downloaded.

**prnter** (`prnter@v6`): explains the "Objednat / Order" button and that the team confirms
payment and delivery. It still cannot place orders (no tool; ADR 0005). Live `prnter_m4`: 8/8.

## Consequences

- No emails yet. The customer gets the order number on screen; the shop contacts them.
  Transactional email (confirmation, status changes) is the next step after My Studio.
- Zásilkovna points are free text; the official widget/API would validate them.
- Order prices are indicative while the demo price list is active (`pricing.indicative`).
