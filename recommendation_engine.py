import re


# ============================================================
# STYLESPhERE - CONTEXT-AWARE OUTFIT RECOMMENDATION ENGINE
# ============================================================


# ============================================================
# BASIC HELPERS
# ============================================================

def normalize(value):
    if value is None:
        return ""

    return str(value).strip().lower()


def split_values(value):
    if not value:
        return []

    if isinstance(value, list):
        values = value
    else:
        values = re.split(r"[,|/]+", str(value))

    return [
        normalize(v)
        for v in values
        if normalize(v)
    ]


def price_of(item):
    try:
        value = item.get("item_price")

        if value is None or value == "":
            value = item.get("budget")

        return float(value or 0)

    except (TypeError, ValueError):
        return 0.0


def item_key(item):
    if not item:
        return None

    return (
        item.get("item_id")
        or item.get("id")
        or normalize(item.get("name"))
    )


def item_text(item):
    if not item:
        return ""

    return " ".join([
        normalize(item.get("name")),
        normalize(item.get("style")),
        normalize(item.get("occasion")),
        normalize(item.get("mood")),
        normalize(item.get("colour_family")),
        normalize(item.get("body_type")),
        normalize(item.get("preferred_fit")),
        normalize(item.get("item_type"))
    ])


def has_word(item, words):
    text = item_text(item)

    return any(
        normalize(word) in text
        for word in words
    )


# ============================================================
# ITEM TYPES
# ============================================================

def is_top(item):
    return normalize(item.get("item_type")) in {
        "top",
        "tops"
    }


def is_bottom(item):
    return normalize(item.get("item_type")) in {
        "bottom",
        "bottoms"
    }


def is_shoe(item):
    return normalize(item.get("item_type")) in {
        "shoe",
        "shoes",
        "footwear"
    }


def is_accessory(item):
    return normalize(item.get("item_type")) in {
        "accessory",
        "accessories",
        "watch",
        "cap",
        "hat",
        "bracelet",
        "bag",
        "handbag",
        "purse",
        "sunglasses",
        "jewellery",
        "jewelry",
        "belt",
        "scarf"
    }


def is_one_piece(item):
    item_type = normalize(
        item.get("item_type")
    )

    return item_type in {
        "one-piece",
        "one piece",
        "dress",
        "traditional dress",
        "traditional outfit",
        "ethnic",
        "ethnic outfit"
    }


def is_traditional_dress(item):
    if not item:
        return False

    item_type = normalize(
        item.get("item_type")
    )

    style = normalize(
        item.get("style")
    )

    name = normalize(
        item.get("name")
    )

    occasion = normalize(
        item.get("occasion")
    )

    if item_type in {
        "traditional dress",
        "traditional",
        "traditional outfit",
        "ethnic",
        "ethnic outfit"
    }:
        return True

    if is_top(item) or is_bottom(item):
        return False

    if style in {
        "traditional",
        "ethnic"
    }:
        return True

    if any(
        word in name
        for word in [
            "saree",
            "sari",
            "anarkali",
            "lehenga",
            "salwar",
            "traditional outfit",
            "ethnic outfit"
        ]
    ):
        return True

    if (
        occasion in {
            "wedding",
            "festive",
            "diwali",
            "navratri"
        }
        and style in {
            "traditional",
            "ethnic"
        }
    ):
        return True

    return False


# ============================================================
# COLOURS
# ============================================================

COLOUR_MAP = {

    "red": {
        "red",
        "maroon",
        "burgundy",
        "wine"
    },

    "pink": {
        "pink",
        "rose",
        "blush"
    },

    "blue": {
        "blue",
        "navy",
        "navyblue",
        "denim",
        "sky"
    },

    "green": {
        "green",
        "olive",
        "sage",
        "mint"
    },

    "yellow": {
        "yellow",
        "mustard"
    },

    "orange": {
        "orange",
        "rust",
        "peach"
    },

    "purple": {
        "purple",
        "lavender",
        "violet"
    },

    "brown": {
        "brown",
        "chocolate",
        "camel",
        "tan"
    },

    "beige": {
        "beige",
        "cream",
        "ivory",
        "off white",
        "off-white"
    },

    "white": {
        "white"
    },

    "black": {
        "black"
    },

    "grey": {
        "grey",
        "gray",
        "charcoal"
    }
}


def detect_colours(item):
    text = item_text(item)

    found = set()

    for family, colours in COLOUR_MAP.items():

        for colour in colours:

            if colour in text:
                found.add(family)

    return found


def profile_colours(profile):

    value = (
        profile.get("favourite_colours")
        or profile.get("favorite_colours")
        or ""
    )

    result = set()

    for part in split_values(value):

        for family, names in COLOUR_MAP.items():

            if (
                part == family
                or part in names
                or family in part
            ):
                result.add(family)

    return result


def request_colours(request_text):

    text = normalize(
        request_text
    )

    result = set()

    for family, names in COLOUR_MAP.items():

        if family in text:
            result.add(family)

        for name in names:

            if name in text:
                result.add(family)

    return result


# ============================================================
# STYLE
# ============================================================

def profile_styles(profile):

    value = (
        profile.get("preferred_styles")
        or profile.get("preferred_style")
        or ""
    )

    return set(
        split_values(value)
    )


def request_styles(request_text):

    text = normalize(
        request_text
    )

    styles = {
        "casual",
        "minimal",
        "western",
        "college",
        "formal",
        "party",
        "traditional",
        "ethnic",
        "trendy",
        "streetwear",
        "elegant",
        "classic",
        "sporty",
        "festive"
    }

    return {
        style
        for style in styles
        if style in text
    }


# ============================================================
# OCCASION
# ============================================================

def normalize_occasion(value):

    value = normalize(
        value
    )

    mapping = {

        "festival": "festive",
        "festive": "festive",

        "wedding": "wedding",

        "party": "party",

        "college": "college",

        "casual": "casual",

        "office": "formal",
        "formal": "formal",

        "date": "date",

        "traditional": "traditional",

        "travel": "vacation",
        "vacation": "vacation",

        "sporty": "sporty"
    }

    return mapping.get(
        value,
        value
    )


OCCASION_WORDS = {

    "college": {
        "college",
        "casual",
        "everyday",
        "trendy"
    },

    "casual": {
        "casual",
        "everyday",
        "relaxed"
    },

    "party": {
        "party",
        "night",
        "glam",
        "trendy"
    },

    "wedding": {
        "wedding",
        "formal",
        "party",
        "ethnic",
        "traditional",
        "elegant"
    },

    "festive": {
        "festival",
        "festive",
        "traditional",
        "ethnic",
        "party"
    },

    "traditional": {
        "traditional",
        "ethnic",
        "festive"
    },

    "formal": {
        "formal",
        "office",
        "elegant",
        "classic"
    },

    "date": {
        "date",
        "casual",
        "party",
        "elegant"
    },

    "sporty": {
        "sporty",
        "sports",
        "active",
        "gym"
    },

    "vacation": {
        "vacation",
        "travel",
        "holiday",
        "beach",
        "resort",
        "casual"
    }
}


# ============================================================
# BUDGET
# ============================================================

def accessory_count_for_budget(budget):

    if budget < 3000:
        return 0

    if budget < 4000:
        return 2

    return 3


def full_look_allowed(budget):

    return budget >= 3000


# ============================================================
# BASIC ITEM VALIDATION
# ============================================================
def top_bottom_compatible(
    top,
    bottom
):

    if not top or not bottom:
        return False

    top_text = item_text(
        top
    )

    bottom_text = item_text(
        bottom
    )

    # ========================================================
    # FORMAL
    # ========================================================

    if (
        "formal" in top_text
        and any(
            word in bottom_text
            for word in [
                "jogger",
                "cargo",
                "sweatpants"
            ]
        )
    ):
        return False

    if (
        "formal" in bottom_text
        and any(
            word in top_text
            for word in [
                "hoodie",
                "sweatshirt",
                "t-shirt",
                "tee"
            ]
        )
    ):
        return False

    # ========================================================
    # PARTY
    # ========================================================

    party_top = any(
        word in top_text
        for word in [
            "party",
            "partywear",
            "party wear",
            "cocktail",
            "glam",
            "sequin",
            "sequin",
            "mesh"
        ]
    )

    party_bottom = any(
        word in bottom_text
        for word in [
            "party",
            "partywear",
            "party wear",
            "cocktail",
            "glam",
            "sequin"
        ]
    )

    casual_bottom = any(
        word in bottom_text
        for word in [
            "jogger",
            "sweatpant"
        ]
    )

    casual_top = any(
        word in top_text
        for word in [
            "sweatshirt",
            "hoodie",
            "basic tee",
            "t-shirt",
            "tshirt"
        ]
    )

    if party_top and casual_bottom:
        return False

    if party_bottom and casual_top:
        return False

    # ========================================================
    # SPORTY
    # ========================================================

    sporty_top = any(
        word in top_text
        for word in [
            "sporty",
            "sports",
            "gym",
            "athletic",
            "running",
            "activewear"
        ]
    )

    formal_bottom = (
        "formal" in bottom_text
    )

    if (
        sporty_top
        and formal_bottom
    ):
        return False

    # ========================================================
    # TRADITIONAL
    # ========================================================

    traditional_top = any(
        word in top_text
        for word in [
            "kurti",
            "kurta",
            "ethnic",
            "traditional",
            "anarkali"
        ]
    )

    traditional_bottom = any(
        word in bottom_text
        for word in [
            "ethnic",
            "traditional",
            "palazzo",
            "salwar"
        ]
    )

    if (
        traditional_top
        and not traditional_bottom
    ):
        return False

    # ========================================================
    # HOODIE / SWEATSHIRT WITH DRESSY BOTTOM
    # ========================================================

    dressy_bottom = any(
        word in bottom_text
        for word in [
            "formal",
            "party",
            "partywear",
            "cocktail",
            "sequin"
        ]
    )

    if (
        casual_top
        and dressy_bottom
    ):
        return False

    return True

def item_allowed(
    item,
    gender,
    budget
):

    item_gender = normalize(
        item.get("gender")
    )

    if gender and item_gender not in {
        gender,
        "all",
        "unisex",
        ""
    }:
        return False

    price = price_of(
        item
    )

    if (
        price <= 0
        or price > budget
    ):
        return False

    image = normalize(
        item.get("image")
    )

    return bool(
        image
    )


# ============================================================
# PERSONALIZATION SCORE
# ============================================================
def item_score(
    item,
    profile,
    occasion,
    mood,
    user_request
):

    score = 0

    item_name = normalize(
        item.get("name")
    )

    item_style = normalize(
        item.get("style")
    )

    item_occasion = normalize(
        item.get("occasion")
    )

    item_mood = normalize(
        item.get("mood")
    )

    item_type = normalize(
        item.get("item_type")
    )

    preferred_styles = profile_styles(
        profile
    )

    preferred_colours = profile_colours(
        profile
    )

    requested_styles = request_styles(
        user_request
    )

    requested_colours = request_colours(
        user_request
    )

    # ========================================================
    # DIRECT USER REQUEST MATCH
    # ========================================================

    request_text = normalize(
        user_request
    )

    # Important product keywords
    request_keywords = [
        "mesh",
        "off shoulder",
        "off-shoulder",
        "offshoulder",
        "crop",
        "cropped",
        "oversized",
        "fitted",
        "shirt",
        "t shirt",
        "tee",
        "top",
        "sweatshirt",
        "hoodie",
        "blouse",
        "tank",
        "camisole",
        "jeans",
        "denim",
        "joggers",
        "cargo",
        "skirt",
        "palazzo",
        "wide leg",
        "trouser",
        "dress",
        "gown",
        "saree",
        "lehenga",
        "kurti",
        "kurta",
        "anarkali",
        "salwar",
        "sharara",
        "sneakers",
        "heels",
        "boots",
        "sandals"
    ]

    for keyword in request_keywords:

        if keyword in request_text:

            if keyword in item_name:
                score += 100

            elif keyword in item_style:
                score += 70

            elif keyword in item_occasion:
                score += 50

            elif keyword in item_mood:
                score += 40

            elif keyword == "top" and item_type == "top":
                score += 35

            elif keyword in {
                "jeans",
                "denim"
            } and item_type == "bottom":
                score += 35

            elif keyword == "skirt" and item_type == "bottom":
                score += 35

            elif keyword in {
                "joggers",
                "cargo",
                "palazzo",
                "trouser",
                "wide leg"
            } and item_type == "bottom":
                score += 35

            elif keyword in {
                "dress",
                "gown"
            } and item_type in {
                "dress",
                "one piece"
            }:
                score += 35

    # ========================================================
    # PREFERRED STYLE
    # ========================================================

    if item_style in preferred_styles:
        score += 25

    if item_style in requested_styles:
        score += 35

    # ========================================================
    # COLOUR MATCH
    # ========================================================

    if detect_colours(
        item
    ) & preferred_colours:

        score += 20

    if detect_colours(
        item
    ) & requested_colours:

        score += 30

    # ========================================================
    # OCCASION
    # ========================================================

    if occasion:

        if item_occasion == occasion:
            score += 30

        if has_word(
            item,
            OCCASION_WORDS.get(
                occasion,
                set()
            )
        ):

            score += 15

    # ========================================================
    # MOOD
    # ========================================================

    if mood:

        if item_mood == mood:
            score += 20

        if has_word(
            item,
            {mood}
        ):

            score += 10

    # ========================================================
    # BODY TYPE
    # ========================================================

    profile_body = normalize(
        profile.get("body_type")
    )

    item_body = normalize(
        item.get("body_type")
    )

    if item_body in {
        "",
        "all",
        "universal"
    }:

        score += 8

    elif (
        profile_body
        and item_body == profile_body
    ):

        score += 25

    # ========================================================
    # FIT
    # ========================================================

    preferred_fit = normalize(
        profile.get("preferred_fit")
    )

    item_fit = normalize(
        item.get("preferred_fit")
    )

    if item_fit in {
        "",
        "all",
        "universal"
    }:

        score += 5

    elif (
        preferred_fit
        and item_fit == preferred_fit
    ):

        score += 15

    return score


# ============================================================
# CONTEXT DETECTION
# ============================================================

def styling_context(
    top,
    bottom,
    one_piece,
    occasion,
    mood,
    user_request
):

    text_parts = []

    for item in [
        top,
        bottom,
        one_piece
    ]:

        if item:

            text_parts.extend([
                str(item.get("name", "")),
                str(item.get("style", "")),
                str(item.get("occasion", "")),
                str(item.get("mood", "")),
                str(item.get("colour_family", "")),
                str(item.get("item_type", ""))
            ])

    text_parts.extend([
        str(occasion or ""),
        str(mood or ""),
        str(user_request or "")
    ])

    text = " ".join(
        text_parts
    ).lower()

    return {

        "traditional": any(
            word in text
            for word in [
                "traditional",
                "ethnic",
                "kurta",
                "kurti",
                "saree",
                "lehenga",
                "salwar",
                "anarkali",
                "diwali",
                "navratri",
                "festive"
            ]
        ),

        "party": any(
            word in text
            for word in [
                "party",
                "partywear",
                "party wear",
                "cocktail",
                "evening",
                "night out",
                "glam"
            ]
        ),

        "college": any(
            word in text
            for word in [
                "college",
                "campus",
                "student"
            ]
        ),

        "formal": any(
            word in text
            for word in [
                "formal",
                "office",
                "work",
                "business"
            ]
        ),

        "casual": any(
            word in text
            for word in [
                "casual",
                "everyday",
                "daily",
                "relaxed"
            ]
        ),

        "streetwear": any(
            word in text
            for word in [
                "streetwear",
                "street",
                "edgy",
                "urban"
            ]
        ),

        "sporty": any(
            word in text
            for word in [
                "sporty",
                "gym",
                "athletic",
                "workout",
                "running"
            ]
        ),

        "vacation": any(
            word in text
            for word in [
                "vacation",
                "holiday",
                "beach",
                "travel",
                "resort"
            ]
        ),

        "wedding": any(
            word in text
            for word in [
                "wedding",
                "bridal",
                "ceremony"
            ]
        ),

        "date": any(
            word in text
            for word in [
                "date",
                "date night",
                "romantic"
            ]
        ),

        "skirt": (
            "skirt" in text
        ),

        "jeans": (
            "jeans" in text
            or "denim" in text
        ),

        "kurti": (
            "kurti" in text
            or "kurta" in text
        ),

        "dress": any(
            word in text
            for word in [
                "dress",
                "gown",
                "one piece",
                "pattu",
                "silk saree"
            ]
        ),

        "pattu": any(
            word in text
            for word in [
                "pattu",
                "silk saree",
                "silk dress"
            ]
        ),

        "off_shoulder": any(
            word in text
            for word in [
                "off shoulder",
                "off-shoulder",
                "offshoulder"
            ]
        )
    }


# ============================================================
# SHOE SCORE
# ============================================================

def contextual_shoe_score(
    shoe,
    top,
    bottom,
    one_piece,
    occasion,
    mood,
    user_request
):

    if not shoe:
        return -999

    context = styling_context(
        top,
        bottom,
        one_piece,
        occasion,
        mood,
        user_request
    )

    text = " ".join([
        normalize(shoe.get("name")),
        normalize(shoe.get("style")),
        normalize(shoe.get("occasion")),
        normalize(shoe.get("mood")),
        normalize(shoe.get("colour_family"))
    ])

    score = 0

    sneaker = (
        "sneaker" in text
    )

    heel = (
        "heel" in text
    )

    flat = (
        "flat" in text
        or "sandal" in text
    )

    boot = (
        "boot" in text
        or "chelsea" in text
    )

    ethnic = any(
        word in text
        for word in [
            "ethnic",
            "jutti",
            "juti",
            "mojari"
        ]
    )

    running = (
        "running" in text
        or "athletic" in text
    )

    if context["pattu"]:

        if heel:
            score += 150

        if ethnic:
            score += 70

        if flat:
            score -= 40

        if sneaker:
            score -= 100

        if boot:
            score -= 100

    elif context["traditional"]:

        if ethnic:
            score += 130

        if flat:
            score += 80

        if heel:
            score += 60

        if sneaker:
            score -= 80

        if boot:
            score -= 60

    elif (
        context["party"]
        or context["dress"]
    ):

        if heel:
            score += 130

        if boot:
            score += 30

        if flat:
            score -= 30

        if sneaker:
            score -= 60

    elif context["skirt"]:

        if boot:
            score += 100

        if heel:
            score += 70

        if sneaker:
            score += 25

        if flat:
            score += 10

    elif context["formal"]:

        if heel:
            score += 80

        if boot:
            score += 40

        if flat:
            score += 25

        if sneaker:
            score -= 70

    elif context["sporty"]:

        if running:
            score += 150

        if sneaker:
            score += 100

        if heel:
            score -= 120

        if ethnic:
            score -= 100

    elif context["streetwear"]:

        if sneaker:
            score += 110

        if boot:
            score += 80

        if heel:
            score -= 70

    elif context["college"]:

        if sneaker:
            score += 110

        if flat:
            score += 45

        if boot:
            score += 40

        if heel:
            score -= 70

    elif context["casual"]:

        if sneaker:
            score += 80

        if flat:
            score += 55

        if boot:
            score += 35

        if heel:
            score -= 25

    if context["vacation"]:

        if flat:
            score += 70

        if sneaker:
            score += 65

        if heel:
            score += 10

    outfit_colours = set()

    for item in [
        top,
        bottom,
        one_piece
    ]:

        if item:
            outfit_colours |= detect_colours(
                item
            )

    shoe_colours = detect_colours(
        shoe
    )

    if shoe_colours & outfit_colours:
        score += 10

    return score


# ============================================================
# ACCESSORY CATEGORY
# ============================================================

def accessory_category(item):

    text = item_text(
        item
    )

    if "watch" in text:
        return "watch"

    if "bracelet" in text:
        return "bracelet"

    if (
        "cap" in text
        or "hat" in text
    ):
        return "cap"

    if any(
        word in text
        for word in [
            "backpack",
            "bag",
            "tote",
            "purse",
            "handbag"
        ]
    ):
        return "bag"

    if (
        "sunglasses" in text
        or "sunglass" in text
        or "glasses" in text
    ):
        return "sunglasses"

    if any(
        word in text
        for word in [
            "necklace",
            "earring",
            "jhumka",
            "jhumki",
            "jewellery",
            "jewelry",
            "chain"
        ]
    ):
        return "jewellery"

    if "belt" in text:
        return "belt"

    if any(
        word in text
        for word in [
            "scarf",
            "stole",
            "dupatta"
        ]
    ):
        return "scarf"

    return "accessory"


# ============================================================
# ACCESSORY SCORE
# ============================================================

def contextual_accessory_score(
    accessory,
    top,
    bottom,
    one_piece,
    occasion,
    mood,
    user_request
):

    if not accessory:
        return -999

    context = styling_context(
        top,
        bottom,
        one_piece,
        occasion,
        mood,
        user_request
    )

    category = accessory_category(
        accessory
    )

    score = 0

    # --------------------------------------------------------
    # TRADITIONAL
    #
    # Traditional gets priority over casual/college.
    # Jhumkas/jewellery are encouraged here.
    # --------------------------------------------------------

    if context["traditional"]:

        if category == "jewellery":
            score += 150

        elif category == "bracelet":
            score += 100

        elif category == "bag":
            score += 45

        elif category == "watch":
            score += 25

        elif category == "cap":
            score -= 100

        elif category == "sunglasses":
            score -= 70

    # --------------------------------------------------------
    # WEDDING
    # --------------------------------------------------------

    elif context["wedding"]:

        if category == "jewellery":
            score += 160

        elif category == "bracelet":
            score += 110

        elif category == "bag":
            score += 45

        elif category == "cap":
            score -= 100

        elif category == "sunglasses":
            score -= 80

    # --------------------------------------------------------
    # PARTY
    # --------------------------------------------------------

    elif context["party"]:

        if category == "jewellery":
            score += 120

        elif category == "bracelet":
            score += 90

        elif category == "bag":
            score += 80

        elif category == "watch":
            score += 45

        elif category == "cap":
            score -= 90

    # --------------------------------------------------------
    # COLLEGE
    # --------------------------------------------------------

    elif context["college"]:

        if category == "bag":
            score += 110

        elif category == "cap":
            score += 90

        elif category == "watch":
            score += 80

        elif category == "sunglasses":
            score += 65

        elif category == "bracelet":
            score += 25

        elif category == "jewellery":
            score -= 180

    # --------------------------------------------------------
    # STREETWEAR
    # --------------------------------------------------------

    elif context["streetwear"]:

        if category == "cap":
            score += 120

        elif category == "sunglasses":
            score += 100

        elif category == "bag":
            score += 95

        elif category == "watch":
            score += 55

        elif category == "belt":
            score += 35

        elif category == "jewellery":
            score -= 160

    # --------------------------------------------------------
    # SPORTY
    # --------------------------------------------------------

    elif context["sporty"]:

        if category == "cap":
            score += 110

        elif category == "bag":
            score += 80

        elif category == "watch":
            score += 60

        elif category == "sunglasses":
            score += 50

        elif category == "jewellery":
            score -= 180

    # --------------------------------------------------------
    # FORMAL
    # --------------------------------------------------------

    elif context["formal"]:

        if category == "watch":
            score += 110

        elif category == "belt":
            score += 100

        elif category == "bag":
            score += 65

        elif category == "bracelet":
            score += 30

        elif category == "cap":
            score -= 100

        elif category == "jewellery":
            score += 20

    # --------------------------------------------------------
    # CASUAL / JEANS
    #
    # Strong penalty for jewellery prevents jhumkas/earrings
    # from appearing with casual sweatshirt + jeans looks.
    # --------------------------------------------------------

    elif (
        context["casual"]
        or context["jeans"]
    ):

        if category == "watch":
            score += 65

        elif category == "sunglasses":
            score += 65

        elif category == "bag":
            score += 60

        elif category == "cap":
            score += 55

        elif category == "bracelet":
            score += 25

        elif category == "jewellery":
            score -= 220

    # --------------------------------------------------------
    # VACATION
    # --------------------------------------------------------

    elif context["vacation"]:

        if category == "sunglasses":
            score += 120

        elif category == "bag":
            score += 100

        elif category == "cap":
            score += 75

        elif category == "watch":
            score += 40

        elif category == "jewellery":
            score -= 60

    # --------------------------------------------------------
    # DATE
    # --------------------------------------------------------

    elif context["date"]:

        if category == "jewellery":
            score += 80

        elif category == "bracelet":
            score += 65

        elif category == "bag":
            score += 65

        elif category == "watch":
            score += 40

    # --------------------------------------------------------
    # OFF-SHOULDER
    # --------------------------------------------------------

    if (
        context["off_shoulder"]
        and not context["traditional"]
    ):

        if category == "bag":
            score += 60

        elif category == "bracelet":
            score += 55

        elif category == "jewellery":
            score += 50

        elif category == "watch":
            score += 35

    return score


# ============================================================
# ACCESSORY COMPATIBILITY
# ============================================================

def accessories_compatible(
    selected,
    candidate
):

    category = accessory_category(
        candidate
    )

    for existing in selected:

        if (
            accessory_category(existing)
            == category
        ):
            return False

    return True


# ============================================================
# CHOOSE ACCESSORIES
# ============================================================

def choose_accessories(
    accessories,
    budget_left,
    profile,
    occasion,
    mood,
    user_request,
    number_needed,
    top=None,
    bottom=None,
    one_piece=None,
    variation=0
):

    if (
        budget_left <= 0
        or number_needed <= 0
    ):
        return []

    scored = []

    for item in accessories:

        price = price_of(
            item
        )

        if (
            price <= 0
            or price > budget_left
        ):
            continue

        score = (
            item_score(
                item,
                profile,
                occasion,
                mood,
                user_request
            )
            +
            contextual_accessory_score(
                item,
                top,
                bottom,
                one_piece,
                occasion,
                mood,
                user_request
            )
        )

        scored.append(
            (
                item,
                score
            )
        )

    if not scored:
        return []

    scored.sort(
        key=lambda pair: (
            pair[1],
            str(
                item_key(
                    pair[0]
                )
            )
        ),
        reverse=True
    )

    # Small controlled variation.
    # It does not destroy the recommendation quality.
    if (
        len(scored)
        > number_needed * 2
        and variation > 0
    ):

        pool_size = min(
            len(scored),
            10
        )

        pool = scored[:pool_size]

        start = (
            variation * 2
        ) % pool_size

        pool = (
            pool[start:]
            +
            pool[:start]
        )

        pool.sort(
            key=lambda pair: pair[1],
            reverse=True
        )

        scored = (
            pool
            +
            scored[pool_size:]
        )

    selected = []

    remaining = budget_left

    for item, _score in scored:

        if len(selected) >= number_needed:
            break

        price = price_of(
            item
        )

        if price > remaining:
            continue

        if not accessories_compatible(
            selected,
            item
        ):
            continue

        selected.append(
            item
        )

        remaining -= price

    return selected


# ============================================================
# CHOOSE SHOES
# ============================================================

def choose_shoe(
    shoes,
    remaining_budget,
    profile,
    occasion,
    mood,
    user_request,
    top=None,
    bottom=None,
    one_piece=None,
    variation=0
):

    if remaining_budget <= 0:
        return None

    available = [
        shoe
        for shoe in shoes
        if price_of(shoe)
        <= remaining_budget
    ]

    if not available:
        return None

    scored = []

    for shoe in available:

        score = (
            item_score(
                shoe,
                profile,
                occasion,
                mood,
                user_request
            )
            +
            contextual_shoe_score(
                shoe,
                top,
                bottom,
                one_piece,
                occasion,
                mood,
                user_request
            )
        )

        scored.append(
            (
                shoe,
                score
            )
        )

    scored.sort(
        key=lambda pair: (
            pair[1],
            str(
                item_key(
                    pair[0]
                )
            )
        ),
        reverse=True
    )

    if not scored:
        return None

    # Only vary among the strongest candidates.
    pool_size = min(
        len(scored),
        8
    )

    pool = scored[:pool_size]

    index = (
        variation
        % pool_size
    )

    return pool[index][0]


# ============================================================
# BUILD ONE LOOK
# ============================================================

def build_look(
    top,
    bottom,
    one_piece,
    shoes,
    accessories,
    profile,
    occasion,
    mood,
    user_request,
    budget,
    variation
):

    base_items = []

    if top:
        base_items.append(
            top
        )

    if bottom:
        base_items.append(
            bottom
        )

    if one_piece:
        base_items.append(
            one_piece
        )

    base_price = sum(
        price_of(item)
        for item in base_items
    )

    if base_price > budget:
        return None

    remaining = (
        budget
        - base_price
    )

    shoe = None

    if full_look_allowed(
        budget
    ):

        shoe = choose_shoe(
            shoes,
            remaining,
            profile,
            occasion,
            mood,
            user_request,
            top=top,
            bottom=bottom,
            one_piece=one_piece,
            variation=variation
        )

        if shoe is None:
            return None

        shoe_price = price_of(
            shoe
        )

        if shoe_price > remaining:
            return None

        remaining -= shoe_price

    accessory_count = (
        accessory_count_for_budget(
            budget
        )
    )

    accessory_list = []

    if (
        full_look_allowed(budget)
        and accessory_count
    ):

        accessory_list = choose_accessories(
            accessories,
            remaining,
            profile,
            occasion,
            mood,
            user_request,
            accessory_count,
            top=top,
            bottom=bottom,
            one_piece=one_piece,
            variation=variation
        )

    total_price = (
        base_price
        + price_of(shoe)
        + sum(
            price_of(item)
            for item in accessory_list
        )
    )

    if total_price > budget:
        return None

    score = sum(
        item_score(
            item,
            profile,
            occasion,
            mood,
            user_request
        )
        for item in base_items
    )

    if shoe:

        score += (
            item_score(
                shoe,
                profile,
                occasion,
                mood,
                user_request
            )
            +
            contextual_shoe_score(
                shoe,
                top,
                bottom,
                one_piece,
                occasion,
                mood,
                user_request
            )
        )

    for accessory in accessory_list:

        score += (
            item_score(
                accessory,
                profile,
                occasion,
                mood,
                user_request
            )
            +
            contextual_accessory_score(
                accessory,
                top,
                bottom,
                one_piece,
                occasion,
                mood,
                user_request
            )
        )

    traditional_dress = (
        one_piece
        if (
            one_piece
            and is_traditional_dress(
                one_piece
            )
        )
        else None
    )

    return {
        "top": top,
        "bottom": bottom,
        "one_piece": one_piece,
        "traditional_dress": traditional_dress,
        "shoes": shoe,
        "accessories": accessory_list,
        "total_price": total_price,
        "score": score
    }


# ============================================================
# LOOK DIVERSITY
# ============================================================

def core_signature(
    look
):

    return (
        item_key(
            look.get("top")
        ),

        item_key(
            look.get("bottom")
        ),

        item_key(
            look.get("one_piece")
        ),

        item_key(
            look.get("traditional_dress")
        )
    )


def look_shoe_key(
    look
):

    return item_key(
        look.get("shoes")
    )


def look_accessory_keys(
    look
):

    return {
        item_key(item)
        for item in look.get(
            "accessories",
            []
        )
        if item_key(item) is not None
    }


def looks_are_different(
    first,
    second
):

    if (
        core_signature(first)
        != core_signature(second)
    ):
        return True

    if (
        look_shoe_key(first)
        != look_shoe_key(second)
    ):
        return True

    return (
        look_accessory_keys(first)
        != look_accessory_keys(second)
    )


def choose_four(
    looks,
    require_shoes=False
):

    if not looks:
        return []

    if require_shoes:

        looks = [
            look
            for look in looks
            if look.get("shoes")
            is not None
        ]

    if not looks:
        return []

    # --------------------------------------------------------
    # Remove exact duplicate looks
    # --------------------------------------------------------

    unique = []

    seen = set()

    for look in looks:

        signature = (
            core_signature(
                look
            ),

            look_shoe_key(
                look
            ),

            tuple(
                sorted(
                    look_accessory_keys(
                        look
                    )
                )
            )
        )

        if signature in seen:
            continue

        seen.add(
            signature
        )

        unique.append(
            look
        )

    selected = []

    used_tops = set()
    used_bottoms = set()
    used_one_pieces = set()
    used_shoes = set()
    used_pairs = set()
    used_accessories = set()

    def top_key(look):

        return item_key(
            look.get("top")
        )

    def bottom_key(look):

        return item_key(
            look.get("bottom")
        )

    def one_piece_key(look):

        return (
            item_key(
                look.get("one_piece")
            )
            or
            item_key(
                look.get("traditional_dress")
            )
        )

    def shoe_key(look):

        return item_key(
            look.get("shoes")
        )

    def accessory_signature(look):

        return tuple(
            sorted(
                look_accessory_keys(
                    look
                )
            )
        )

    def pair_key(look):

        return (
            top_key(look),
            bottom_key(look),
            one_piece_key(look)
        )

    def diversity_score(look):

        score = 0

        current_top = top_key(
            look
        )

        current_bottom = bottom_key(
            look
        )

        current_one_piece = one_piece_key(
            look
        )

        current_shoe = shoe_key(
            look
        )

        current_pair = pair_key(
            look
        )

        current_accessories = (
            accessory_signature(
                look
            )
        )

        if (
            current_top is not None
            and current_top
            not in used_tops
        ):
            score += 150

        if (
            current_bottom is not None
            and current_bottom
            not in used_bottoms
        ):
            score += 150

        if (
            current_one_piece is not None
            and current_one_piece
            not in used_one_pieces
        ):
            score += 180

        if (
            current_shoe is not None
            and current_shoe
            not in used_shoes
        ):
            score += 200

        if current_pair not in used_pairs:
            score += 120
        else:
            score -= 250

        if (
            current_accessories
            and current_accessories
            not in used_accessories
        ):
            score += 90

        score += (
            float(
                look.get(
                    "score",
                    0
                )
            )
            * 0.10
        )

        return score

    remaining = list(
        unique
    )

    while (
        remaining
        and len(selected) < 4
    ):

        chosen = max(
            remaining,
            key=diversity_score
        )

        selected.append(
            chosen
        )

        remaining.remove(
            chosen
        )

        current_top = top_key(
            chosen
        )

        current_bottom = bottom_key(
            chosen
        )

        current_one_piece = one_piece_key(
            chosen
        )

        current_shoe = shoe_key(
            chosen
        )

        current_pair = pair_key(
            chosen
        )

        current_accessories = (
            accessory_signature(
                chosen
            )
        )

        if current_top is not None:
            used_tops.add(
                current_top
            )

        if current_bottom is not None:
            used_bottoms.add(
                current_bottom
            )

        if current_one_piece is not None:
            used_one_pieces.add(
                current_one_piece
            )

        if current_shoe is not None:
            used_shoes.add(
                current_shoe
            )

        used_pairs.add(
            current_pair
        )

        if current_accessories:
            used_accessories.add(
                current_accessories
            )

    return selected[:4]


# ============================================================
# MAIN RECOMMENDATION FUNCTION
# ============================================================

def get_recommendations(
    connection,
    profile,
    selected_occasion,
    selected_mood,
    user_request
):

    occasion = normalize_occasion(
        selected_occasion
    )

    mood = normalize(
        selected_mood
    )

    user_request = (
        user_request
        or ""
    ).strip()

    gender = normalize(
        profile.get("gender")
    )

    if gender in {
        "female",
        "woman",
        "women"
    }:

        gender = "women"

    elif gender in {
        "male",
        "man",
        "men"
    }:

        gender = "men"

    else:

        gender = ""

    # --------------------------------------------------------
    # BUDGET
    # --------------------------------------------------------

    try:

        budget = float(
            profile.get("budget")
            or 0
        )

    except (
        TypeError,
        ValueError
    ):

        budget = 0

    if budget <= 0:
        budget = 100000

    # --------------------------------------------------------
    # LOAD DATABASE
    # --------------------------------------------------------

    cursor = connection.cursor(
        dictionary=True
    )

    try:

        cursor.execute(
            """
            select
                item_id,
                gender,
                item_type,
                name,
                style,
                occasion,
                mood,
                body_type,
                preferred_fit,
                colour_family,
                budget,
                image,
                source_outfit_id,
                item_price
            from style_item
            """
        )

        all_items = cursor.fetchall()

    finally:

        cursor.close()

    # --------------------------------------------------------
    # VALID ITEMS
    # --------------------------------------------------------

    valid_items = [
        item
        for item in all_items
        if item_allowed(
            item,
            gender,
            budget
        )
    ]

    print(
        "TOTAL ITEMS:",
        len(all_items)
    )

    print(
        "VALID ITEMS:",
        len(valid_items)
    )

    # --------------------------------------------------------
    # GROUPS
    # --------------------------------------------------------

    tops = [
        item
        for item in valid_items
        if is_top(item)
    ]

    bottoms = [
        item
        for item in valid_items
        if is_bottom(item)
    ]

    shoes = [
        item
        for item in valid_items
        if is_shoe(item)
    ]

    accessories = [
        item
        for item in valid_items
        if is_accessory(item)
    ]

    one_pieces = [
        item
        for item in valid_items
        if (
            is_one_piece(item)
            and not is_accessory(item)
            and not is_top(item)
            and not is_bottom(item)
        )
    ]

    traditional_dresses = [
        item
        for item in one_pieces
        if is_traditional_dress(
            item
        )
    ]

    # --------------------------------------------------------
    # SORT GROUPS
    # --------------------------------------------------------

    groups = [
        tops,
        bottoms,
        shoes,
        accessories,
        one_pieces,
        traditional_dresses
    ]

    for group in groups:

        group.sort(
            key=lambda item: (
                item_score(
                    item,
                    profile,
                    occasion,
                    mood,
                    user_request
                ),
                str(
                    item_key(
                        item
                    )
                )
            ),
            reverse=True
        )

    print(
        "TOPS:",
        len(tops)
    )

    print(
        "BOTTOMS:",
        len(bottoms)
    )

    print(
        "SHOES:",
        len(shoes)
    )

    print(
        "ACCESSORIES:",
        len(accessories)
    )

    print(
        "ONE PIECES:",
        len(one_pieces)
    )

    print(
        "TRADITIONAL:",
        len(traditional_dresses)
    )

    candidates = []

    # ========================================================
    # OCCASION TYPE
    # ========================================================

    traditional_occasion = occasion in {
        "wedding",
        "festive",
        "diwali",
        "navratri",
        "traditional"
    }

    # ========================================================
    # LOW-BUDGET NORMAL LOOKS
    # ========================================================

    if (
        not full_look_allowed(
            budget
        )
        and not traditional_occasion
    ):

        for top in tops[:20]:

            for bottom in bottoms[:20]:

                if (
                    price_of(top)
                    + price_of(bottom)
                    > budget
                ):
                    continue

                if not top_bottom_compatible(
                    top,
                    bottom
                ):
                    continue

                look = build_look(
                    top,
                    bottom,
                    None,
                    shoes,
                    accessories,
                    profile,
                    occasion,
                    mood,
                    user_request,
                    budget,
                    0
                )

                if look:
                    candidates.append(
                        look
                    )

    # ========================================================
    # TRADITIONAL / WEDDING / FESTIVE
    # ========================================================

    if traditional_occasion:

        traditional_tops = [
            item
            for item in tops
            if normalize(
                item.get("style")
            ) in {
                "traditional",
                "ethnic"
            }
        ]

        traditional_bottoms = [
            item
            for item in bottoms
            if normalize(
                item.get("style")
            ) in {
                "traditional",
                "ethnic"
            }
        ]

        # ----------------------------------------------------
        # Traditional top + bottom
        # ----------------------------------------------------

        for top in traditional_tops[:20]:

            for bottom in traditional_bottoms[:20]:

                if not top_bottom_compatible(
                    top,
                    bottom
                ):
                    continue

                if (
                    price_of(top)
                    + price_of(bottom)
                    > budget
                ):
                    continue

                for variation in range(8):

                    look = build_look(
                        top,
                        bottom,
                        None,
                        shoes,
                        accessories,
                        profile,
                        occasion,
                        mood,
                        user_request,
                        budget,
                        variation
                    )

                    if look:

                        look["score"] += 40

                        candidates.append(
                            look
                        )

        # ----------------------------------------------------
        # Complete traditional dresses
        # ----------------------------------------------------

        for dress in traditional_dresses[:30]:

            if price_of(dress) > budget:
                continue

            for variation in range(12):

                look = build_look(
                    None,
                    None,
                    dress,
                    shoes,
                    accessories,
                    profile,
                    occasion,
                    mood,
                    user_request,
                    budget,
                    variation
                )

                if look:

                    look["traditional_dress"] = dress

                    look["score"] += 50

                    candidates.append(
                        look
                    )

    # ========================================================
    # NORMAL FULL LOOKS
    # ========================================================

    if (
        full_look_allowed(
            budget
        )
        and not traditional_occasion
    ):

        # ----------------------------------------------------
        # Top + Bottom
        # ----------------------------------------------------

        for top in tops[:20]:

            for bottom in bottoms[:20]:

                if not top_bottom_compatible(
                    top,
                    bottom
                ):
                    continue

                if (
                    price_of(top)
                    + price_of(bottom)
                    > budget
                ):
                    continue

                for variation in range(8):

                    look = build_look(
                        top,
                        bottom,
                        None,
                        shoes,
                        accessories,
                        profile,
                        occasion,
                        mood,
                        user_request,
                        budget,
                        variation
                    )

                    if look:
                        candidates.append(
                            look
                        )

        # ----------------------------------------------------
        # One-piece / dress
        # ----------------------------------------------------

        for dress in one_pieces[:30]:

            if price_of(dress) > budget:
                continue

            for variation in range(12):

                look = build_look(
                    None,
                    None,
                    dress,
                    shoes,
                    accessories,
                    profile,
                    occasion,
                    mood,
                    user_request,
                    budget,
                    variation
                )

                if look:
                    candidates.append(
                        look
                    )

    # ========================================================
    # REQUEST BONUS
    # ========================================================

    requested_styles = request_styles(
        user_request
    )

    requested_colours = request_colours(
        user_request
    )

    for candidate in candidates:

        bonus = 0

        items = []

        for key in [
            "top",
            "bottom",
            "one_piece",
            "traditional_dress",
            "shoes"
        ]:

            item = candidate.get(
                key
            )

            if item:
                items.append(
                    item
                )

        items.extend(
            candidate.get(
                "accessories",
                []
            )
        )

        for item in items:

            if normalize(
                item.get("style")
            ) in requested_styles:

                bonus += 15

            if (
                detect_colours(item)
                &
                requested_colours
            ):

                bonus += 15

        # ----------------------------------------------------
        # Traditional
        # ----------------------------------------------------

        if occasion in {
            "wedding",
            "festive",
            "traditional"
        }:

            if candidate.get(
                "traditional_dress"
            ):

                bonus += 80

            if candidate.get(
                "one_piece"
            ):

                if has_word(
                    candidate["one_piece"],
                    {
                        "traditional",
                        "ethnic",
                        "kurta",
                        "kurti",
                        "saree",
                        "lehenga",
                        "anarkali",
                        "pattu",
                        "silk"
                    }
                ):

                    bonus += 70

        # ----------------------------------------------------
        # College
        # ----------------------------------------------------

        if occasion == "college":

            shoe = candidate.get(
                "shoes"
            )

            if (
                shoe
                and "sneaker"
                in normalize(
                    shoe.get("name")
                )
            ):

                bonus += 50

        # ----------------------------------------------------
        # Party
        # ----------------------------------------------------

        if occasion == "party":

            shoe = candidate.get(
                "shoes"
            )

            if (
                shoe
                and "heel"
                in normalize(
                    shoe.get("name")
                )
            ):

                bonus += 60

        candidate["score"] += bonus

    # ========================================================
    # FINAL SELECTION
    # ========================================================

    print(
        "TOTAL CANDIDATES:",
        len(candidates)
    )

    recommendations = choose_four(
        candidates,
        require_shoes=full_look_allowed(
            budget
        )
    )

    print(
        "TOTAL RECOMMENDATIONS:",
        len(recommendations)
    )

    # ========================================================
    # DEBUG
    # ========================================================

    for index, recommendation in enumerate(
        recommendations,
        start=1
    ):

        print(
            "LOOK",
            index,

            "TOP:",
            recommendation.get(
                "top",
                {}
            ).get("name")
            if recommendation.get("top")
            else None,

            "BOTTOM:",
            recommendation.get(
                "bottom",
                {}
            ).get("name")
            if recommendation.get("bottom")
            else None,

            "ONE PIECE:",
            recommendation.get(
                "one_piece",
                {}
            ).get("name")
            if recommendation.get("one_piece")
            else None,

            "SHOE:",
            recommendation.get(
                "shoes",
                {}
            ).get("name")
            if recommendation.get("shoes")
            else None,

            "ACCESSORIES:",
            [
                item.get("name")
                for item in recommendation.get(
                    "accessories",
                    []
                )
            ],

            "PRICE:",
            recommendation.get(
                "total_price",
                0
            )
        )

    # ========================================================
    # FINAL RESULT FORMAT
    # ========================================================

    final_result = []

    for recommendation in recommendations:

        accessory_list = (
            recommendation.get(
                "accessories",
                []
            )
        )

        final_result.append({

            "top":
                recommendation.get(
                    "top"
                ),

            "bottom":
                recommendation.get(
                    "bottom"
                ),

            "one_piece":
                recommendation.get(
                    "one_piece"
                ),

            "traditional_dress":
                recommendation.get(
                    "traditional_dress"
                ),

            "shoes":
                recommendation.get(
                    "shoes"
                ),

            "accessory":
                (
                    accessory_list[0]
                    if accessory_list
                    else None
                ),

            "accessories":
                accessory_list,

            "total_price":
                round(
                    float(
                        recommendation.get(
                            "total_price",
                            0
                        )
                    ),
                    2
                )
        })

    return final_result