from database import matching


print(matching({
  "age": 31,
  "gender": "male",
  "ethnicity": "Asian",
  "location": {
    "city": "Pokhara",
    "country": "Nepal"
  },
  "personality": ["creative", "spiritual", "empathetic", "soft-spoken"],
  "interests": ["folk music", "photography", "cultural heritage", "handicrafts"],
  "hobbies": ["painting thangka art", "reading Nepali poetry", "nature walks"],
  "sports": ["yoga", "light trekking"],
  "communication": {
    "texting": "medium",
    "tone": "gentle and expressive",
    "emojis": True
  },
  "relationship_history": {
    "exes": 2,
    "longest": "2 years",
    "last_end_reason": "value mismatch"
  },
  "deal_breakers": ["ego issues", "lack of empathy", "closed-mindedness"],
  "deal_makers": ["emotionally aware", "culturally respectful", "artistic"],
  "goals": ["open an art gallery", "teach art to kids", "travel across the Himalayas"]
},))