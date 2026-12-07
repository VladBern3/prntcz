"""prnter's business tools: thin adapters over domain services (no business logic here).

Read tools: catalog, stock, the customer's open design. Write tools: a saved quote (an
owned record, harmless to repeat). Design changes are only *proposed*: the customer applies
them in the UI through the normal design API, which validates again.
"""

import uuid
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.ai.tools.base import Tool, ToolContext, ToolError, ToolResult, Toolset
from app.models import Product
from app.schemas.designs import DesignDocument, Placement
from app.schemas.quotes import Decoration, QuoteRequest, StockRequest
from app.services import catalog, designs, pricing

Size = Annotated[str, Field(min_length=1, max_length=8)]


class NoInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class QuoteInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_slug: Annotated[str, Field(max_length=80)] = "classic-tshirt"
    color_code: Annotated[str, Field(max_length=32, description="Color code from get_catalog")]
    quantities: Annotated[
        dict[Size, Annotated[int, Field(ge=1, le=10_000)]],
        Field(min_length=1, max_length=10, description='Items per size, e.g. {"M": 10, "L": 20}'),
    ]
    decorations: Annotated[
        list[Decoration],
        Field(max_length=5, description="One entry per decorated area"),
    ] = []


class PlacementChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    index: Annotated[int, Field(ge=0, le=9, description="Placement index from get_current_design")]
    area: Annotated[str | None, Field(max_length=32, description="Move the logo to this area")] = (
        None
    )
    method: Literal["print", "embroidery"] | None = None


class DesignChangeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    color_code: Annotated[str | None, Field(max_length=32)] = None
    quantities: Annotated[
        dict[Size, Annotated[int, Field(ge=0, le=10_000)]] | None,
        Field(max_length=10, description="Replaces all quantities; sizes left out become 0"),
    ] = None
    placements: Annotated[list[PlacementChange], Field(max_length=10)] = []


def _czk(minor: int) -> float:
    return round(minor / 100, 2)


def get_catalog(ctx: ToolContext, db: Session, _: NoInput) -> ToolResult:
    products = []
    for p in catalog.list_products(db):
        colors: dict[str, dict] = {}
        sizes: list[str] = []
        for v in p.variants:
            colors.setdefault(v.color_code, {"code": v.color_code, "name": v.color_name_en})
            if v.size not in sizes:
                sizes.append(v.size)
        products.append(
            {
                "slug": p.slug,
                "name": p.name_en,
                "colors": list(colors.values()),
                "sizes": sizes,
                "areas": [
                    {
                        "code": a.code,
                        "name": a.name_en,
                        "width_mm": a.width_mm,
                        "height_mm": a.height_mm,
                        "methods": a.methods,
                    }
                    for a in p.print_areas
                ],
                "max_quantity_per_size": 10_000,
            }
        )
    return ToolResult({"products": products, "prices": "use calculate_quote"})


def catalog_summary(db: Session) -> str:
    """Codes the tools accept, as a system block after the stable prompt (cached with it).

    Deterministic (catalog order by id): the same bytes on every request until the catalog
    changes, so it stays in the prompt cache. No prices and no stock: those only come from tools.
    """
    lines = [
        "## Current catalog",
        "",
        "Codes to use with the tools (live data from the shop). Prices and stock are not listed "
        "here: get them only from calculate_quote and check_stock.",
    ]
    for p in catalog.list_products(db):
        colors: dict[str, str] = {}
        sizes: list[str] = []
        for v in p.variants:
            colors.setdefault(v.color_code, v.color_name_en)
            if v.size not in sizes:
                sizes.append(v.size)
        lines += [
            f"- product {p.slug}: {p.name_en}",
            "  colors: " + ", ".join(f"{code} ({name})" for code, name in colors.items()),
            "  sizes: " + ", ".join(sizes),
            "  areas: "
            + "; ".join(
                f"{a.code} ({a.name_en}, {a.width_mm}x{a.height_mm} mm: {', '.join(a.methods)})"
                for a in p.print_areas
            ),
        ]
    return "\n".join(lines)


def check_stock(ctx: ToolContext, db: Session, args: StockRequest) -> ToolResult:
    lines = pricing.check_stock(db, args)
    return ToolResult({"stock": [x.model_dump() for x in lines]})


def calculate_quote(ctx: ToolContext, db: Session, args: QuoteInput) -> ToolResult:
    req = QuoteRequest(**args.model_dump())
    q = pricing.create_quote(db, ctx.principal, req, source="assistant")
    return ToolResult(
        {
            "quote_id": str(q.id),
            "currency": q.currency,
            "lines": [
                {
                    "item": x.label,
                    "quantity": x.quantity,
                    "unit": _czk(x.unit_minor),
                    "total": _czk(x.total_minor),
                }
                for x in q.lines
            ],
            "total": _czk(q.total_minor),
            "total_quantity": q.total_quantity,
            "vat_included": q.vat_included,
            "delivery_included": q.delivery_included,
            "valid_until": q.expires_at.date().isoformat(),
            "indicative": q.indicative,
            "out_of_stock_sizes": [s.size for s in q.stock if not s.available],
        }
    )


def _current_design(ctx: ToolContext, db: Session) -> tuple[designs.DesignOut, Product]:
    if ctx.design_id is None:
        raise ToolError(
            "no_design",
            "No saved design is open. Ask the customer to open or save a design in the designer.",
        )
    design = designs.get_design(db, ctx.principal, ctx.design_id)  # ownership re-checked
    product = catalog.get_product(db, design.product_slug)
    if product is None:
        raise ToolError("no_design", "The design's product is no longer available.")
    return design, product


def get_current_design(ctx: ToolContext, db: Session, _: NoInput) -> ToolResult:
    design, product = _current_design(ctx, db)
    areas = {a.code: a for a in product.print_areas}
    doc = design.document
    return ToolResult(
        {
            "product_slug": design.product_slug,
            "revision": design.revision,
            "color_code": doc.color_code,
            "quantities": doc.quantities,
            "placements": [
                {
                    "index": i,
                    "area": p.area,
                    "method": p.method,
                    "width_mm": round(p.width * areas[p.area].width_mm)
                    if p.area in areas
                    else None,
                    "height_mm": round(p.height * areas[p.area].height_mm)
                    if p.area in areas
                    else None,
                }
                for i, p in enumerate(doc.placements)
            ],
        }
    )


def _move(p: Placement, src, dst) -> Placement:
    """Same physical size in the new area (shrunk to fit), centered."""
    w_mm, h_mm = p.width * src.width_mm, p.height * src.height_mm
    scale = min(1.0, dst.width_mm / w_mm, dst.height_mm / h_mm)
    w = max(0.01, min(1.0, w_mm * scale / dst.width_mm))
    h = max(0.01, min(1.0, h_mm * scale / dst.height_mm))
    return p.model_copy(
        update={"area": dst.code, "width": w, "height": h, "x": (1 - w) / 2, "y": (1 - h) / 2}
    )


def propose_design_change(ctx: ToolContext, db: Session, args: DesignChangeInput) -> ToolResult:
    design, product = _current_design(ctx, db)
    old = design.document
    areas = {a.code: a for a in product.print_areas}
    placements = list(old.placements)
    changes: list[dict] = []

    for c in args.placements:
        if c.index >= len(placements):
            raise ToolError("invalid", f"There is no placement {c.index}.")
        p = placements[c.index]
        if c.area and c.area != p.area:
            if c.area not in areas or p.area not in areas:
                raise ToolError("invalid", f"Unknown area {c.area!r}.")
            changes.append({"field": f"placements.{c.index}.area", "from": p.area, "to": c.area})
            p = _move(p, areas[p.area], areas[c.area])
        if c.method and c.method != p.method:
            changes.append(
                {"field": f"placements.{c.index}.method", "from": p.method, "to": c.method}
            )
            p = p.model_copy(update={"method": c.method})
        placements[c.index] = p

    color = args.color_code or old.color_code
    if color != old.color_code:
        changes.append({"field": "color_code", "from": old.color_code, "to": color})
    quantities = old.quantities
    if args.quantities is not None:
        quantities = {k: v for k, v in args.quantities.items() if v > 0}
        if quantities != old.quantities:
            changes.append({"field": "quantities", "from": old.quantities, "to": quantities})
    if not changes:
        raise ToolError("no_change", "The design already looks like that.")

    new = DesignDocument(color_code=color, placements=placements, quantities=quantities)
    designs.validate_document(db, ctx.principal, product, new)  # same rules as manual edits
    proposal = {
        "proposal_id": str(uuid.uuid4()),
        "design_id": str(design.id),
        "expected_revision": design.revision,
        "document": new.model_dump(mode="json"),
        "changes": changes,
    }
    return ToolResult(
        {
            "status": "proposed",
            "note": "Shown to the customer with an Apply button. Nothing is changed until they "
            "apply it.",
            "changes": changes,
        },
        event=("design_patch_proposed", proposal),
    )


SHOP_TOOLS = Toolset(
    [
        Tool(
            "get_catalog",
            "Products the shop offers: colors, sizes, print areas with their size in mm and the "
            "decoration methods allowed there. No prices (use calculate_quote).",
            NoInput,
            get_catalog,
        ),
        Tool(
            "check_stock",
            "Whether the requested quantity per size is in stock for a product color.",
            StockRequest,
            check_stock,
        ),
        Tool(
            "calculate_quote",
            "The only source of prices. Calculates and saves a price quote (CZK incl. VAT, "
            "delivery excluded) for a color, quantities per size and decorated areas. Call it for "
            "any price question; never compute or estimate prices yourself.",
            QuoteInput,
            calculate_quote,
            writes=True,
        ),
        Tool(
            "get_current_design",
            "The design the customer has open in the designer: color, quantities and logo "
            "placements (area, method, size). Fails with no_design if none is open.",
            NoInput,
            get_current_design,
        ),
        Tool(
            "propose_design_change",
            "Propose changes to the open design: color, quantities per size, or a logo's area or "
            "method (by placement index). The customer sees the change and decides whether to "
            "apply it; it is not applied by this tool.",
            DesignChangeInput,
            propose_design_change,
        ),
    ]
)
