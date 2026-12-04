!pip install transformers

from transformers import pipeline
generator = pipeline("text-generation",model="gpt2")

"""from transformers import pipeline imports the highest-level inference API from the Hugging Face Transformers library. It lets you run pretrained AI models for tasks like text classification, generation, translation, and image or audio processing in just a few lines of code—automatically handling tokenization, model execution, and output post-processing behind the scenes.

How It Works

A pipeline bundles three steps into a single callable object:
1. Preprocessing. Converts raw input (text, image, or audio) into numerical tensors using a tokenizer or feature extractor.
2. Model Inference. Passes those tensors through a pretrained neural network.
3. Post-processing. Translates raw model predictions (logits) into human-readable labels, scores, or generated text.

• "text-generation" — Completes prompts or powers chat assistants.
• "text-classification" — Categorizes text or analyzes sentimen("sentiment-analysis" works as an alias).

• "token-classification" — Identifies entities like names, dates, and locations ("ner" works as an alias).

• "automatic-speech-recognition" — Transcribes spoken audio files into text.

• "object-detection" / "image-classification" — Identifies and locates objects within images.
"""

prompt = "The name is bond james bond,"
result = generator(prompt, num_return_sequences=5)
print(result[0]['generated_text'])

result = generator(prompt, max_length=100, num_return_sequences=5,temperature=0.7,top_k=50,top_p=0.95,do_sample=True)
print(result[0]['generated_text'])

"""• max_length=100: Stops writing once the total length (your prompt + the new AI text) reaches 100 tokens.

• num_return_sequences=5: Tells the AI to write 5 different versions of the story instead of just 1.

• do_sample=True: Turns on "creativity mode." Without this, the AI always picks the single most predictable next word, which would make all 5 stories completely identical.

• temperature=0.7: Controls how wild or safe the word choices are (usually between 0.1 and 1.0). 0.7 is a balanced sweet spot—creative enough to be interesting, but focused enough to make sense.

• top_k=50: Limits the AI to choosing only from the 50 most likely next words, filtering out bizarre or nonsensical words.

• top_p=0.95: Narrows that pool further by picking only from the smallest group of top words whose combined probability adds up to 95%.

• print(result['generated_text']): Even though the AI wrote 5 stories (result through result), this line still only prints the 1st story (result).

How to Print All 5 Stories

If you want to read all 5 versions the AI generated, use a for loop instead of ``:
python
result = generator(
    
    prompt,
    max_length=100,
    num_return_sequences=5,
    temperature=0.7,
    top_k=50,
    top_p=0.95,
    do_sample=True
)

for i, story in enumerate(result):
   
    print(f"--- Story {i + 1} ---")
    print(story['generated_text'])

"""
