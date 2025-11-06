"""
Construction vocabulary corrections for post-processing transcripts
"""

CONSTRUCTION_VOCAB_CORRECTIONS = {
    # Materials
    r'\bre bar\b': 'rebar',
    r'\bform work\b': 'formwork',
    r'\bdry wall\b': 'drywall',

    # Safety
    r'\bP\.?P\.?E\.?\b': 'PPE',
    r'\bO\.?S\.?H\.?A\.?\b': 'OSHA',
    r'\bL\.?O\.?T\.?O\.?\b': 'LOTO',

    # Grid references
    r'\bgrid bee (\w+)\b': r'Grid B\1',
    r'\bgrid be (\w+)\b': r'Grid B\1',
    r'\bgrid see (\w+)\b': r'Grid C\1',
    r'\bgrid ay (\w+)\b': r'Grid A\1',

    # Trades (normalize slang)
    r'\bsparky\b': 'electrician',
    r'\bchippy\b': 'carpenter',
    r'\bplumber\b': 'plumber',

    # Measurements
    r'\bmm\b': 'millimeters',
    r'\bcm\b': 'centimeters',
    r'\bm²\b': 'square meters',
}

CONSTRUCTION_TERMINOLOGY = [
    # Materials
    "rebar", "formwork", "scaffolding", "drywall", "studs", "joists", "trusses",
    "flashing", "membrane", "silicone", "caulking", "grout", "mortar", "concrete",
    "steel", "timber", "plywood", "gypsum", "insulation",

    # Safety
    "PPE", "hardhat", "safety vest", "safety glasses", "gloves", "harness",
    "OSHA", "WorkSafe NZ", "confined space", "LOTO", "hot work",

    # Locations
    "grid line", "elevation", "level", "bay", "stairwell", "mechanical room",
    "basement", "roof", "floor slab",

    # Trades
    "electrician", "plumber", "carpenter", "concrete finisher", "roofer",
    "HVAC technician", "glazier", "painter", "tiler",

    # Equipment
    "excavator", "bulldozer", "bobcat", "scissor lift", "boom lift",
    "concrete mixer", "jackhammer", "circular saw", "drill",
]
