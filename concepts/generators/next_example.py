# --- What is a generator expression? ---
#
# A generator expression is like a list comprehension, but lazy.
# It doesn't build the whole list upfront — it produces one item at a time.
#
# List comprehension  (builds everything immediately):
#   [x * 2 for x in range(5)]  →  [0, 2, 4, 6, 8]
#
# Generator expression (produces one item at a time, on demand):
#   (x * 2 for x in range(5))  →  a generator object (nothing computed yet)
#
# The difference is the brackets: [] vs ()

# --- Simple example: searching a list ---

parameters = [
    {"name": "region",      "value": "us-east-1"},
    {"name": "instance_id", "value": "i-0abc123"},
    {"name": "env",         "value": "learning"},
]

# Goal: find the value where name == "instance_id"

# --- Option A: for loop (works, but verbose) ---
instance_id = None
for p in parameters:
    if p["name"] == "instance_id":
        instance_id = p["value"]
        break  # stop as soon as we find it

print("Option A:", instance_id)  # i-0abc123

# --- Option B: next() with a generator expression (Pythonic) ---
#
# next() pulls the *first* item out of any iterable.
# Feed it a generator expression that filters as it goes,
# and it stops the moment it finds a match — just like the break above.
#
# Syntax breakdown:
#   next(
#     (p["value"] for p in parameters if p["name"] == "instance_id"),
#     None   ← default if nothing is found
#   )

instance_id = next(
    (p["value"] for p in parameters if p["name"] == "instance_id"),
    None,
)

print("Option B:", instance_id)  # i-0abc123

# --- What happens when nothing matches? ---
missing = next(
    (p["value"] for p in parameters if p["name"] == "does_not_exist"),
    None,  # without this default, Python raises StopIteration
)

print("Missing:", missing)  # None — safe, no crash
