"""
look_payload.py

Builds the payload used by ai_stylist.html and look_details.html.

Each product has ONE shopping URL only.
The URL is stored in style_item.shopping_url.

The user sees only "Shop This Look".
The marketplace name is not shown.
"""

from flask import url_for

from recommendation_engine import (
    detect_colours,
    item_key,
    normalize,
    price_of,
    profile_colours,
    profile_styles,
)


DEFAULT_REASON = (
    "This look was selected using your StyleSphere style profile."
)


GARMENT_TYPES = {
    "Top",
    "Bottom",
    "One-piece",
    "Traditional",
}


# ---------------------------------------------------------
# PRICE FORMAT
# ---------------------------------------------------------

def format_inr(amount):

    number = int(round(float(amount or 0)))

    digits = str(abs(number))

    if len(digits) > 3:

        head = digits[:-3]
        tail = digits[-3:]

        groups = []

        while len(head) > 2:

            groups.insert(
                0,
                head[-2:]
            )

            head = head[:-2]

        if head:
            groups.insert(
                0,
                head
            )

        digits = ",".join(
            groups + [tail]
        )

    return (
        ("-" if number < 0 else "")
        + "₹"
        + digits
    )


# ---------------------------------------------------------
# JOIN WORDS
# ---------------------------------------------------------

def _join(words):

    words = list(words)

    if len(words) <= 1:
        return "".join(words)

    return (
        ", ".join(words[:-1])
        + " and "
        + words[-1]
    )


# ---------------------------------------------------------
# SHOPPING LINK
# ---------------------------------------------------------

def resolve_shop_url(item):

    if not item:
        return None

    item_id = item.get("item_id")

    shopping_url = str(
        item.get("shopping_url")
        or ""
    ).strip()

    if not item_id:
        return None

    if not shopping_url:
        return None

    if not shopping_url.lower().startswith(
        ("http://", "https://")
    ):
        return None

    return url_for(
        "shop_product",
        item_id=item_id
    )


# ---------------------------------------------------------
# BUILD ONE ITEM
# ---------------------------------------------------------

def build_item(item_type, item):

    price = price_of(item)

    return {
        "item_id": item.get("item_id"),

        "type": item_type,

        "name": (
            item.get("name")
            or item_type
        ),

        "image": item.get("image"),

        "price": price,

        "price_display": format_inr(
            price
        ),

        "shopping_url": resolve_shop_url(
            item
        ),
    }


# ---------------------------------------------------------
# BUILD PERSONALIZED REASON
# ---------------------------------------------------------

def build_reason(
    profile,
    raw_items,
    occasion,
    mood
):

    body_type = normalize(
        profile.get("body_type")
    )

    fit = normalize(
        profile.get("preferred_fit")
    )

    favourite_colours = profile_colours(
        profile
    )

    favourite_styles = profile_styles(
        profile
    )

    look_colours = set()

    matched_styles = set()

    fit_match = False

    body_match = False

    for item in raw_items:

        look_colours |= detect_colours(
            item
        )

        style = normalize(
            item.get("style")
        )

        if (
            style
            and style in favourite_styles
        ):
            matched_styles.add(
                style
            )

        if (
            fit
            and normalize(
                item.get("preferred_fit")
            ) == fit
        ):
            fit_match = True

        if (
            body_type
            and normalize(
                item.get("body_type")
            ) == body_type
        ):
            body_match = True

    context_parts = []

    if occasion:

        context_parts.append(
            "is built for your "
            + normalize(occasion)
            + " plans"
        )

    if mood:

        context_parts.append(
            "suits a "
            + normalize(mood)
            + " mood"
        )

    match_parts = []

    shared_colours = sorted(
        look_colours
        & favourite_colours
    )

    if shared_colours:

        match_parts.append(
            "uses your favourite "
            + _join(shared_colours)
        )

    if matched_styles:

        match_parts.append(
            "matches your "
            + _join(
                sorted(matched_styles)
            )
            + " style"
        )

    if fit_match:

        match_parts.append(
            "keeps the "
            + fit
            + " fit you prefer"
        )

    if body_match:

        match_parts.append(
            "is picked for your "
            + body_type
            + " body type"
        )

    sentences = []

    if context_parts:

        sentences.append(
            "This look "
            + " and ".join(
                context_parts
            )
            + "."
        )

    if match_parts:

        start = (
            "It "
            if context_parts
            else "This look "
        )

        sentences.append(
            start
            + _join(match_parts)
            + "."
        )

    return (
        " ".join(sentences)
        or DEFAULT_REASON
    )


# ---------------------------------------------------------
# BUILD COMPLETE LOOK
# ---------------------------------------------------------

def build_look_payload(
    recommendation,
    index,
    profile,
    occasion,
    mood
):

    top = recommendation.get(
        "top"
    )

    bottom = recommendation.get(
        "bottom"
    )

    one_piece = recommendation.get(
        "one_piece"
    )

    traditional = recommendation.get(
        "traditional_dress"
    )

    shoes = recommendation.get(
        "shoes"
    )

    accessories = [
        accessory
        for accessory in recommendation.get(
            "accessories",
            []
        )
        if accessory
    ]

    # Prevent the same product from appearing
    # twice as One-piece and Traditional.
    listed_traditional = traditional

    if (
        traditional
        and one_piece
        and item_key(traditional)
        == item_key(one_piece)
    ):

        listed_traditional = None

    # -----------------------------------------------------
    # COLLECT ITEMS
    # -----------------------------------------------------

    slots = [
        ("Top", top),
        ("Bottom", bottom),
        ("One-piece", one_piece),
        ("Traditional", listed_traditional),
        ("Footwear", shoes),
    ]

    slots += [
        ("Accessory", accessory)
        for accessory in accessories
    ]

    slots = [
        (label, item)
        for label, item in slots
        if item
    ]

    raw_items = [
        item
        for _, item in slots
    ]

    items = [
        build_item(
            label,
            item
        )
        for label, item in slots
    ]

    # -----------------------------------------------------
    # TOTAL PRICE
    # -----------------------------------------------------

    total_price = sum(
        built["price"]
        for built in items
    )

    # -----------------------------------------------------
    # OUTFIT NAME
    # -----------------------------------------------------

    garment_names = [
        built["name"]
        for built in items
        if built["type"]
        in GARMENT_TYPES
    ]

    accessory_names = [
        built["name"]
        for built in items
        if built["type"]
        == "Accessory"
    ]

    # -----------------------------------------------------
    # FINAL LOOK DATA
    # -----------------------------------------------------

    return {

        "title":
            "Look "
            + str(index),

        "outfit":
            " + ".join(
                garment_names
            ),

        "footwear":
            (
                shoes["name"]
                if shoes
                else
                "No footwear within budget"
            ),

        "accessories":
            (
                ", ".join(
                    accessory_names
                )
                or
                "Minimal accessories"
            ),

        "occasion":
            occasion,

        "mood":
            mood,

        "why_it_suits_you":
            build_reason(
                profile,
                raw_items,
                occasion,
                mood
            ),

        "estimated_budget":
            format_inr(
                total_price
            ),

        "top_image":
            top["image"]
            if top
            else None,

        "bottom_image":
            bottom["image"]
            if bottom
            else None,

        "one_piece_image":
            one_piece["image"]
            if one_piece
            else None,

        "traditional_dress_image":
            (
                traditional["image"]
                if traditional
                else None
            ),

        "shoes_image":
            shoes["image"]
            if shoes
            else None,

        "accessory_images": [
            accessory["image"]
            for accessory in accessories
            if accessory.get("image")
        ],

        "total_price":
            total_price,

        "items":
            items,
    }