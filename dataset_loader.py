import json, os
from PIL import Image

DATASET_PATH = os.path.join(os.path.dirname(__file__), "hazards.json")

with open(DATASET_PATH, "r", encoding="utf-8") as f:
    DATASET = json.load(f)

OBJECTS = {obj["label"]: obj for obj in DATASET["objects"]}


# 🔹 EXISTING FUNCTIONS (UNCHANGED)
def get_hazard(label: str) -> dict | None:
    return OBJECTS.get(label)

def get_tts(label: str, lang: str = "en") -> str:
    obj = get_hazard(label)
    if not obj:
        return f"Unknown object: {label}"
    return obj["tts_announcement"].get(lang, obj["tts_announcement"]["en"])

def get_by_category(category: str) -> list:
    return [o for o in DATASET["objects"] if o["category"] == category]

def is_critical(label: str) -> bool:
    obj = get_hazard(label)
    return obj["category"] == "critical" if obj else False

def should_alarm(label: str) -> bool:
    obj = get_hazard(label)
    return obj["audio_alarm"] if obj else False


# 🔥 NEW FUNCTIONS (IMPORTANT ADDITIONS)

# 1. Get image path
def get_image_path(label: str) -> str | None:
    obj = get_hazard(label)
    if not obj:
        return None
    return obj.get("image_path")


# 2. Load image (for VAE / testing)
def load_image(label: str):
    path = get_image_path(label)
    if not path or not os.path.exists(path):
        print(f"❌ Image not found: {path}")
        return None
    
    return Image.open(path)


# 3. Validate dataset (VERY IMPORTANT)
def validate_dataset():
    print("🔍 Checking dataset...")

    missing = 0

    for obj in DATASET["objects"]:
        path = obj.get("image_path")

        if not path or not os.path.exists(path):
            print(f"❌ Missing image: {path}")
            missing += 1
        else:
            print(f"✅ Found: {path}")

    print(f"\nTotal missing: {missing}")


# 4. Get all image paths (for VAE training)
def get_all_images():
    return [obj["image_path"] for obj in DATASET["objects"] if "image_path" in obj]


# ---------------- TEST ----------------
if __name__ == "__main__":
    print("---- BASIC TEST ----")

    print(get_tts("knife", "hi"))
    print(len(get_by_category("critical")))
    print(is_critical("book"))

    print("\n---- IMAGE TEST ----")
    img = load_image("knife")
    if img:
        img.show()

    print("\n---- VALIDATION ----")
    validate_dataset()