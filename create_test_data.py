import pandas as pd
import random

def generate_hindi_sentence(word_count):
    # Dummy Hindi words
    words = ["नमस्ते", "दुनिया", "आप", "कैसे", "हैं", "मैं", "ठीक", "हूं", "धन्यवाद", "बहुत", "अच्छा", "काम", "कर", "रहे", "हैं"]
    sentence = []
    for _ in range(word_count):
        sentence.append(random.choice(words))
    return " ".join(sentence) + " |"

data = []

# 1. Short (5-10): Target 5%
# Let's create enough to potentially fulfill a large total.
for _ in range(50):
    data.append({"Sentence": generate_hindi_sentence(random.randint(5, 10))})

# 2. Medium (11-20): Target 60%
for _ in range(200):
    data.append({"Sentence": generate_hindi_sentence(random.randint(11, 20))})

# 3. Extra-Medium (21-30): Target 20%
for _ in range(100):
    data.append({"Sentence": generate_hindi_sentence(random.randint(21, 30))})

# 4. Long (31-40): Target 10%
for _ in range(50):
    data.append({"Sentence": generate_hindi_sentence(random.randint(31, 40))})

# 5. Extra-Long (41-55): Target 5%
for _ in range(30):
    data.append({"Sentence": generate_hindi_sentence(random.randint(41, 55))})

# 6. Invalid: Too short
for _ in range(10):
    data.append({"Sentence": generate_hindi_sentence(3)})

# 7. Invalid: Too long
for _ in range(5):
    data.append({"Sentence": generate_hindi_sentence(60)})

# 8. Invalid: Quote mismatch
data.append({"Sentence": '"नमस्ते दुनिया |'}) # Start quote only
data.append({"Sentence": 'नमस्ते दुनिया" |'}) # End quote only (should technically just keep the text if not filtered by other rules, but my cleaner handles start quote removal)

# 9. Dirty whitespace
data.append({"Sentence": "  नमस्ते   दुनिया  |  "})

df = pd.DataFrame(data)
df.to_excel("test_input.xlsx", index=False)
print("Created test_input.xlsx with", len(df), "sentences.")
