import random

from database import Base, SessionLocal, engine
from models import Pet, PetTreat, Purchase, Sponsorship, Treat, User
from run import hash_password

PETS = [
    {
        "slug": "rocky",
        "name": "Rocky",
        "species": "dog",
        "breed": "Terrier mix",
        "age": "3 years",
        "color": "peach",
        "photos": [
            {"src": "rocky-3.jpg", "alt": "Close-up of Rocky's face"},
            {"src": "rocky-1.jpg", "alt": "Rocky, a white and tan terrier mix in a red bow tie, looking at the camera"},
            {"src": "rocky-2.jpg", "alt": "Rocky in profile with his tongue out"},
            {"src": "rocky-4.jpg", "alt": "Rocky standing on a black backdrop"},
            {"src": "rocky-5.jpg", "alt": "Rocky in profile against a light backdrop"},
        ],
        "loves": [
            {"icon": "bone", "short": "Bones", "long": "Meaty bones"},
            {"icon": "fetch", "short": "Fetch", "long": "Playing fetch"},
            {"icon": "chicken", "short": "Chicken", "long": "Grilled chicken"},
        ],
        "intro": "Rocky was left tied to the shelter gate with a red bow tie and a lot of energy. He is a goofy little gentleman who loves fetch and needs help with his dental care.",
        "story": [
            "One cold morning our volunteers found Rocky waiting by the gate, wagging his tail like he already knew this place. He was hungry and a bit thin, but he greeted everyone with a toy in his mouth.",
            "Rocky learned the shelter routine in a week. Now he leads the morning walk group, brings his ball to every new visitor and sleeps like a log after lunch.",
        ],
        "facts": ["Vaccinated", "Microchipped", "Neutered", "Leash trained"],
        "moments": [
            {"emoji": "🎀", "color": "peach", "title": "The day we met", "meta": "Shelter gate · January"},
            {"emoji": "🎾", "color": "yellow", "title": "First game of fetch", "meta": "Second week"},
            {"emoji": "🏡", "color": "sage", "title": "Ready for a home", "meta": "Today"},
        ],
        "really_loves": "Muddy walks, squeaky balls & belly rubs",
        "sponsors": 8,
        "sponsors_goal": 20,
    },
    {
        "slug": "luna",
        "name": "Luna",
        "species": "cat",
        "breed": "Domestic shorthair",
        "age": "1 year",
        "color": "lavender",
        "photos": [
            {"src": "luna-1.jpg", "alt": "Luna, an orange tabby cat with a black collar, sitting in a doorway"},
            {"src": "luna-2.jpg", "alt": "Luna sitting on a small round table"},
            {"src": "luna-3.jpg", "alt": "Luna resting under a chair, looking at the camera"},
            {"src": "luna-4.jpg", "alt": "Luna lying on a table, looking straight ahead"},
            {"src": "luna-5.jpg", "alt": "Luna sitting against a white wall"},
        ],
        "loves": [
            {"icon": "fish", "short": "Tuna", "long": "Tuna"},
            {"icon": "moon", "short": "Naps", "long": "Long naps"},
            {"icon": "sparkles", "short": "Lasers", "long": "Chasing lasers"},
        ],
        "intro": "Found scared in a rainy park, Luna has since bloomed into a cuddle champion. She loves window watching and wet treats, and needs help with regular medical checkups.",
        "story": [
            "A local volunteer found Luna alone after several difficult days outside. Tired and unsure of people, she was brought to Hope & Paws for a warm meal, a health check, and a quiet place to rest.",
            "The first days were all about patience: our care team sat nearby, spoke softly, and let trust grow at its own pace. Today, Luna waits by the door each morning to greet familiar faces — safe, comfortable, and ready for a future filled with love.",
        ],
        "facts": ["Vaccinated", "Microchipped", "Spayed", "Litter trained"],
        "moments": [
            {"emoji": "🌧️", "color": "blue", "title": "The day we met", "meta": "Rainy park · March"},
            {"emoji": "🤝", "color": "peach", "title": "Learning to trust", "meta": "First weeks at the shelter"},
            {"emoji": "🏡", "color": "sage", "title": "Ready for a home", "meta": "Today"},
        ],
        "really_loves": "Nap time, sunny windowsills & chasing lasers",
        "sponsors": 12,
        "sponsors_goal": 20,
    },
    {
        "slug": "milo",
        "name": "Milo",
        "species": "dog",
        "breed": "Border collie",
        "age": "8 months",
        "color": "blue",
        "photos": [
            {"src": "milo-2.jpg", "alt": "Milo peeking out of a metal tub on the grass"},
            {"src": "milo-3.jpg", "alt": "Milo sitting in a tub in the garden"},
            {"src": "milo-4.jpg", "alt": "Milo resting his paws on the edge of a tub"},
            {"src": "milo-5.jpg", "alt": "Milo in a tub on the lawn"},
            {"src": "milo-1.jpg", "alt": "Milo, a brown and white border collie puppy, with his tongue out"},
        ],
        "loves": [
            {"icon": "fetch", "short": "Fetch", "long": "Endless fetch"},
            {"icon": "cookie", "short": "Biscuits", "long": "Crunchy biscuits"},
            {"icon": "sun", "short": "Walks", "long": "Sunny walks"},
        ],
        "intro": "Milo is a curious puppy with more energy than the whole shelter put together. He is learning his first commands and needs help with puppy vaccines and training classes.",
        "story": [
            "Milo came to us with his brothers and sisters from a farm that could not keep them. He was the smallest one, but also the loudest and the bravest.",
            "His siblings already found families, and now it is Milo's turn. He sits on command, loves hiding in the old garden tub and is ready for a home with a big yard.",
        ],
        "facts": ["Vaccinated", "Microchipped", "Dewormed", "Learning to sit"],
        "moments": [
            {"emoji": "🐾", "color": "blue", "title": "The day we met", "meta": "Farm rescue · August"},
            {"emoji": "🛁", "color": "lavender", "title": "Found his favorite tub", "meta": "Shelter garden"},
            {"emoji": "🏡", "color": "sage", "title": "Ready for a home", "meta": "Today"},
        ],
        "really_loves": "Running in circles, biscuits & sunny afternoons",
        "sponsors": 15,
        "sponsors_goal": 20,
    },
    {
        "slug": "daisy",
        "name": "Daisy",
        "species": "dog",
        "breed": "Rescue retriever",
        "age": "4 years",
        "color": "sage",
        "photos": [
            {"src": "daisy-1.jpg", "alt": "Daisy, a cream retriever mix with a chain collar, looking at the camera"},
            {"src": "daisy-2.jpg", "alt": "Daisy tilting her head"},
            {"src": "daisy-3.jpg", "alt": "Daisy lying down with her tongue out"},
            {"src": "daisy-4.jpg", "alt": "Daisy resting on a black blanket"},
            {"src": "daisy-5.jpg", "alt": "Daisy with her eyes closed, relaxing"},
        ],
        "loves": [
            {"icon": "chicken", "short": "Chicken", "long": "Roast chicken"},
            {"icon": "leaf", "short": "Park", "long": "Park days"},
            {"icon": "bone", "short": "Chews", "long": "Long chews"},
        ],
        "intro": "Daisy is the calmest soul at the shelter. She is gentle with kids and other dogs, and needs help with her joint supplements and a soft bed.",
        "story": [
            "Daisy lived with an elderly owner who could no longer take care of her. She arrived with her favorite blanket and a very polite paw shake.",
            "She misses having a family, but she never stops smiling. Daisy is happiest on slow park walks and lying next to someone who is reading a book.",
        ],
        "facts": ["Vaccinated", "Microchipped", "Spayed", "Good with kids"],
        "moments": [
            {"emoji": "🧺", "color": "yellow", "title": "The day we met", "meta": "Owner surrender · May"},
            {"emoji": "🌳", "color": "sage", "title": "First park walk", "meta": "Second day"},
            {"emoji": "🏡", "color": "peach", "title": "Ready for a home", "meta": "Today"},
        ],
        "really_loves": "Slow walks, chicken & quiet evenings",
        "sponsors": 5,
        "sponsors_goal": 15,
    },
    {
        "slug": "pepper",
        "name": "Pepper",
        "species": "cat",
        "breed": "Tuxedo cat",
        "age": "3 years",
        "color": "yellow",
        "photos": [
            {"src": "pepper-1.jpg", "alt": "Pepper, a black and white tuxedo cat, sitting by a window"},
            {"src": "pepper-2.jpg", "alt": "Pepper lying on a patterned rug"},
            {"src": "pepper-3.jpg", "alt": "Pepper crouching on a rug, looking up"},
            {"src": "pepper-4.jpg", "alt": "Close-up of Pepper's face"},
            {"src": "pepper-5.jpg", "alt": "Pepper walking across a rug"},
        ],
        "loves": [
            {"icon": "milk", "short": "Milk", "long": "Warm milk"},
            {"icon": "sofa", "short": "Cuddles", "long": "Sofa cuddles"},
            {"icon": "fish", "short": "Salmon", "long": "Fresh salmon"},
        ],
        "intro": "Pepper always looks ready for a fancy dinner in his black and white suit. He is a big lap cat and needs help with a special diet for his sensitive tummy.",
        "story": [
            "Pepper was found living under a cafe terrace, where the staff fed him leftovers. When the cafe closed for winter, they brought him to us.",
            "At first he hid behind the sofa, but now he owns it. Pepper chooses one person every day and follows them from room to room asking for cuddles.",
        ],
        "facts": ["Vaccinated", "Microchipped", "Neutered", "Litter trained"],
        "moments": [
            {"emoji": "☕", "color": "yellow", "title": "The day we met", "meta": "Cafe terrace · October"},
            {"emoji": "🛋️", "color": "lavender", "title": "Claimed the sofa", "meta": "First month"},
            {"emoji": "🏡", "color": "sage", "title": "Ready for a home", "meta": "Today"},
        ],
        "really_loves": "Warm laps, rugs in the sun & salmon dinners",
        "sponsors": 9,
        "sponsors_goal": 20,
    },
    {
        "slug": "bean",
        "name": "Bean",
        "species": "other",
        "breed": "Rescue rabbit",
        "age": "1 year",
        "color": "pink",
        "photos": [
            {"src": "bean-5.jpg", "alt": "Bean sitting on a red backdrop, full body"},
            {"src": "bean-4.jpg", "alt": "Bean on a red backdrop, side view"},
            {"src": "bean-1.jpg", "alt": "Bean, a ginger rabbit, sitting on a red backdrop facing the camera"},
            {"src": "bean-2.jpg", "alt": "Close-up of Bean with ears up"},
            {"src": "bean-3.jpg", "alt": "Bean sitting in profile on a red backdrop"},
        ],
        "loves": [
            {"icon": "carrot", "short": "Carrots", "long": "Crunchy carrots"},
            {"icon": "wheat", "short": "Hay", "long": "Fresh hay"},
            {"icon": "leaf", "short": "Greens", "long": "Leafy greens"},
        ],
        "intro": "Bean is a fluffy ginger bunny with very fast feet. She loves to explore and needs help with fresh hay and greens every single day.",
        "story": [
            "Bean was a gift that nobody really wanted. After a few months in a small cage on a balcony, her family brought her to the shelter.",
            "Here she finally has space to run. Bean does happy jumps every morning, knows the sound of the veggie box and loves gentle ear scratches.",
        ],
        "facts": ["Vaccinated", "Spayed", "Litter trained", "Indoor only"],
        "moments": [
            {"emoji": "📦", "color": "pink", "title": "The day we met", "meta": "Surrendered · June"},
            {"emoji": "🥕", "color": "peach", "title": "First happy jump", "meta": "First week"},
            {"emoji": "🏡", "color": "sage", "title": "Ready for a home", "meta": "Today"},
        ],
        "really_loves": "Carrot tops, cardboard tunnels & ear scratches",
        "sponsors": 3,
        "sponsors_goal": 10,
    },
]

TREATS = {
    "cat": [
        ("Tuna Bites", "Soft tuna morsels", "food", 12, "🐟", "blue"),
        ("Salmon Crunch", "Crispy wild salmon", "food", 18, "🍣", "peach"),
        ("Warm Cat Milk", "Lactose-free, creamy", "food", 6, "🥛", "lavender"),
        ("Catnip Mouse", "Squeaky, extra fluffy", "toy", 8, "🐭", "sage"),
        ("Yarn Ball", "Endless tangle fun", "toy", 9, "🧶", "pink"),
        ("Laser Pointer", "Chase the red dot", "toy", 15, "🔦", "yellow"),
        ("Cozy Bed", "Plush nap spot", "comfort", 40, "🛏️", "lavender"),
        ("Cat Tree", "Three levels of climbing", "comfort", 1500, "🌳", "sage"),
    ],
    "dog": [
        ("Chicken Jerky", "Slow-dried chicken strips", "food", 14, "🍗", "peach"),
        ("Beef Bone", "Long-lasting chew", "food", 10, "🦴", "yellow"),
        ("Peanut Biscuits", "Crunchy peanut butter bites", "food", 7, "🍪", "lavender"),
        ("Tennis Ball", "Bouncy and bright", "toy", 6, "🎾", "sage"),
        ("Rope Tug", "For tug of war", "toy", 9, "🪢", "blue"),
        ("Squeaky Duck", "Very loud, very fun", "toy", 8, "🦆", "pink"),
        ("Fleece Blanket", "Soft and warm", "comfort", 25, "🧣", "lavender"),
        ("Orthopedic Bed", "Memory foam comfort", "comfort", 1200, "🛏️", "sage"),
    ],
    "other": [
        ("Baby Carrots", "Sweet and crunchy", "food", 5, "🥕", "peach"),
        ("Timothy Hay", "Fresh bale of hay", "food", 8, "🌾", "yellow"),
        ("Fresh Greens", "Lettuce and herbs mix", "food", 6, "🥬", "sage"),
        ("Apple Chips", "Dried apple snacks", "food", 7, "🍎", "pink"),
        ("Willow Ball", "Safe to chew", "toy", 6, "🧺", "blue"),
        ("Play Tunnel", "Hide and zoom", "toy", 20, "🌀", "lavender"),
        ("Hideout House", "Wooden bunny hut", "comfort", 35, "🏠", "sage"),
        ("Big Playpen", "Room to run", "comfort", 900, "🏡", "blue"),
    ],
}

FAVES = {
    "rocky": ["Beef Bone", "Tennis Ball", "Chicken Jerky"],
    "luna": ["Tuna Bites", "Salmon Crunch", "Laser Pointer"],
    "milo": ["Tennis Ball", "Peanut Biscuits", "Rope Tug"],
    "daisy": ["Chicken Jerky", "Beef Bone", "Fleece Blanket"],
    "pepper": ["Warm Cat Milk", "Salmon Crunch", "Cozy Bed"],
    "bean": ["Baby Carrots", "Timothy Hay", "Fresh Greens"],
}

FANS = [
    ("Sarah M.", "sarah@example.com", None, "luna", 2480),
    ("Team Pawsome", "team@example.com", "Office crew", "rocky", 1960),
    ("David K.", "david@example.com", None, "rocky", 1540),
    ("Olivia R.", "olivia@example.com", None, "milo", 1210),
    ("Kim & Joe", "kimjoe@example.com", "Family account", "daisy", 980),
]


def buy_until(db, user, pet, treats, target, rng):
    cheap = [treat for treat in treats if treat.price <= 50]
    spent = 0
    while spent < target:
        treat = rng.choice(cheap)
        db.add(Purchase(user_id=user.id, pet_id=pet.id, treat_id=treat.id, price=treat.price))
        spent += treat.price


def main():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    db = SessionLocal()
    rng = random.Random(7)

    treats_by_species = {}
    for species, items in TREATS.items():
        treats_by_species[species] = []
        for name, description, category, price, emoji, color in items:
            treat = Treat(name=name, description=description, category=category, price=price, emoji=emoji, color=color)
            db.add(treat)
            treats_by_species[species].append(treat)
    db.commit()

    pets = {}
    for data in PETS:
        pet = Pet(**data)
        db.add(pet)
        db.commit()
        pets[pet.slug] = pet
        for position, treat in enumerate(treats_by_species[pet.species]):
            is_fave = treat.name in FAVES[pet.slug]
            db.add(PetTreat(pet_id=pet.id, treat_id=treat.id, position=position, is_fave=is_fave))
    db.commit()

    for name, email, tagline, slug, target in FANS:
        user = User(name=name, email=email, password_hash=hash_password("paws1234"), wags=500, tagline=tagline)
        db.add(user)
        db.commit()
        pet = pets[slug]
        buy_until(db, user, pet, treats_by_species[pet.species], target, rng)
        db.add(Sponsorship(user_id=user.id, pet_id=pet.id))
    db.commit()

    demo = User(name="Hope Paws", email="demo@hopeandpaws.org", password_hash=hash_password("paws1234"), wags=1240)
    db.add(demo)
    db.commit()
    luna = pets["luna"]
    cat_treats = treats_by_species["cat"]
    cozy_bed = next(treat for treat in cat_treats if treat.name == "Cozy Bed")
    db.add(Purchase(user_id=demo.id, pet_id=luna.id, treat_id=cozy_bed.id, price=cozy_bed.price))
    buy_until(db, demo, pets["pepper"], cat_treats, 600, rng)
    db.commit()
    db.close()
    print("Database is ready")


if __name__ == "__main__":
    main()
