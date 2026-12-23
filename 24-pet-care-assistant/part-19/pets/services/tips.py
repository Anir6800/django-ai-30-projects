"""Our own short care tips. The demo mode uses them, so no AI is needed."""

TOPICS = [("food", "Food and water"), ("cleaning", "Cleaning"),
          ("activity", "Play and activity"), ("safety", "Safety at home")]

VET_NOTE = (
    "This is general information, not advice from a vet. If your pet is ill, does not eat "
    "or acts in a strange way, call a vet."
)

TIPS = {
    ("dog", "food"): [
        "Give food that is made for dogs. Most adult dogs do well with two meals a day.",
        "Keep fresh water ready all day.",
        "Never give chocolate, grapes, raisins or onion. They are poisonous for dogs."],
    ("dog", "cleaning"): [
        "Brush the coat a few times a week.",
        "Use a shampoo for dogs, not one for people.",
        "Look at the ears, paws and nails once a week."],
    ("dog", "activity"): [
        "Go for a walk every day.",
        "In summer, walk early or late. A hot road can burn the paws.",
        "Short training games keep a dog busy and happy."],
    ("dog", "safety"): [
        "Never leave a dog in a parked car, not even for a few minutes.",
        "Put a name tag with your phone number on the collar.",
        "Keep medicines and cleaning products out of reach."],
    ("cat", "food"): [
        "Give food that is made for cats. Dog food does not have everything a cat needs.",
        "Milk upsets the stomach of many adult cats. Water is better.",
        "Never give onion, garlic or chocolate. They are poisonous for cats."],
    ("cat", "cleaning"): [
        "Clean the litter box every day.",
        "Brush the coat every week, and more often if the hair is long.",
        "Most cats clean themselves and rarely need a bath."],
    ("cat", "activity"): [
        "Play for about ten minutes, two times a day.",
        "Offer a scratching post, so the sofa stays safe.",
        "A high place near a window is a favourite spot for many cats."],
    ("cat", "safety"): [
        "Put a net on open windows and balconies.",
        "Keep lilies out of the house. These plants are very poisonous for cats.",
        "Look inside the washing machine before you start it."],
    ("bird", "food"): [
        "Mix bird food with small pieces of fresh vegetables.",
        "Change the water every day.",
        "Never give avocado, chocolate or salty snacks."],
    ("bird", "cleaning"): [
        "Remove old food and droppings from the cage every day.",
        "Wash the whole cage once a week and let it dry.",
        "Many birds enjoy a shallow bowl of water for bathing."],
    ("bird", "activity"): [
        "Let the bird fly in a closed room every day, while you watch.",
        "Change the toys from time to time.",
        "Talk to your bird. Many birds feel lonely without company."],
    ("bird", "safety"): [
        "Switch off the ceiling fan before you open the cage.",
        "Keep the cage away from the kitchen. Smoke and pan fumes are dangerous for birds.",
        "Do not put the cage in strong sun."],
    ("rabbit", "food"): [
        "Fresh hay must be ready all day. It is the main food of a rabbit.",
        "Add some leafy greens every day, and only a little sweet fruit.",
        "A rabbit that stops eating needs a vet on the same day."],
    ("rabbit", "cleaning"): [
        "Clean the toilet corner every day.",
        "Brush the coat every week.",
        "Do not bathe a rabbit in water. It causes a lot of stress."],
    ("rabbit", "activity"): [
        "A rabbit needs some hours outside the cage every day.",
        "Give it a box or tunnel to hide in.",
        "Rabbits like company. Spend time with your rabbit every day."],
    ("rabbit", "safety"): [
        "Cover electric wires. Rabbits like to bite them.",
        "Keep the rabbit cool in summer, with shade and fresh water.",
        "Lift a rabbit with both hands and support its back legs."],
    ("fish", "food"): [
        "Give only as much food as the fish can eat in about two minutes.",
        "Too much food makes the water dirty.",
        "Use food for your type of fish."],
    ("fish", "cleaning"): [
        "Change a part of the water every week, not all of it.",
        "Treat tap water with a water conditioner before you add it.",
        "Rinse the filter in old tank water, not under the tap."],
    ("fish", "activity"): [
        "A bigger tank is easier to keep healthy than a small bowl.",
        "Add plants or stones, so the fish can hide.",
        "Ask in the shop which fish can live together."],
    ("fish", "safety"): [
        "Keep the tank away from strong sun.",
        "Never use soap in the tank.",
        "Do not tap on the glass. It frightens the fish."],
}
