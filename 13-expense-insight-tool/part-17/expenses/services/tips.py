"""Simple saving tips from our own rules. Used in demo mode."""


def rule_tips(data):
    tips = []
    for row in data["categories"]:
        if row["over"]:
            extra = row["total"] - row["budget"]
            tips.append(f"{row['name']} is Rs. {extra:.0f} over your budget. "
                        "Set a weekly limit for it next month.")
    # We never ask anyone to save money on health.
    rows = [row for row in data["categories"] if row["name"] != "Health"]
    rising = max(rows, key=lambda row: row["difference"], default=None)
    if data["previous"] and rising and rising["difference"] > 0:
        tips.append(f"{rising['name']} grew the most: Rs. {rising['difference']:.0f} more than "
                    "last month. Look at these expenses first.")
    if data["unusual"]:
        tips.append("For a big purchase, wait one day and compare prices before you pay.")
    if not any(row["budget"] for row in data["categories"]):
        tips.append("Set a budget for your two biggest categories.")
    if not tips:
        tips.append("Well done. You stayed inside your budgets. Move the saved money aside now.")
    return "\n".join(f"- {tip}" for tip in tips)
