from flask import Flask, request, jsonify
from flask_cors import CORS
from youtube_transcript_api import YouTubeTranscriptApi
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import re

app = Flask(__name__)
# Enable CORS for all domains, specifically to allow the Chrome extension to access the API
CORS(app)

print("Loading summarization model globally (this may take a moment)...")
model_name = "t5-small"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
print("Model loaded successfully!")

# In-memory dictionary to hold all generated summaries
summary_cache = {}

def extract_video_id(url):
    pattern = r"(?:v=|\/)([0-9A-Za-z_-]{11}).*"
    match = re.search(pattern, url)
    return match.group(1) if match else None

@app.route('/summary', methods=['GET'])
def summary_api():
    url = request.args.get('url', '')
    print(f"\n[REQUEST] Received request to summarize: {url}")
    
    if not url:
        return jsonify({'error': 'Missing YouTube URL parameter'}), 400
        
    video_id = extract_video_id(url)
    if not video_id:
        return jsonify({'error': 'Invalid YouTube URL provided'}), 400
    
    # 1. Check Cache
    if video_id in summary_cache:
        print(f"[CACHE HIT] Returning instant summary for {video_id}")
        return jsonify({'summary': summary_cache[video_id]}), 200

    print(f"[EXTRACT] Extracted video ID: {video_id}")
    
    # 2. Fetch Transcript
    transcript = get_transcript(video_id)
    if not transcript or not str(transcript).strip():
        return jsonify({'error': 'Failed to fetch transcript (video may not have one or it is disabled)'}), 400
    
    # 3. Generate Summary
    print("[ML] Generating summary via AI chunks...")
    summary = get_summary(transcript)
    if summary is None:
        return jsonify({'error': 'Failed to generate summary'}), 500
    
    # 4. Save to Cache
    summary_cache[video_id] = summary
    print("[SUCCESS] Summary generated and cached successfully!")
    return jsonify({'summary': summary}), 200


def get_transcript(video_id):
    try:
        transcript_list = YouTubeTranscriptApi().list(video_id)
        
        try:
            # Attempt to grab the standard English transcript
            fetched_transcript = transcript_list.find_transcript(['en'])
        except Exception:
            # If standard English isn't found, grab whatever transcript exists and translate to English
            print(f"English transcript missing. Utilizing auto-translate API for {video_id}")
            first_transcript = next(iter(transcript_list))
            fetched_transcript = first_transcript.translate('en')
        
        # Raw data is returned, extract text
        raw_data = fetched_transcript.fetch()
        transcript = ' '.join([s['text'] if isinstance(s, dict) else getattr(s, 'text', '') for s in raw_data])
        return transcript
    except Exception as e:
        print(f"[ERROR] Error fetching/translating transcript for video {video_id}: {str(e)}")
        return None


def get_summary(transcript):
    try:
        # T5 limits tokens to 1024. Long podcasts will fail without chunking.
        words = transcript.split()
        chunk_size = 400 # 400 words fits safely within 1024 tokens globally
        chunks = [' '.join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]
        
        chunk_summaries = []
        for i, chunk in enumerate(chunks):
            # Print progress for very long videos handled in loop
            print(f"  - Summarizing chunk {i+1} of {len(chunks)}")
            inputs = tokenizer("summarize: " + chunk, return_tensors="pt", max_length=1024, truncation=True)
            
            # Dynamically scale summary length
            num_tokens = inputs["input_ids"].shape[1]
            max_len = min(150, max(15, num_tokens // 2))
            min_len = min(30, max(5, num_tokens // 4))
            
            summary_ids = model.generate(inputs["input_ids"], max_length=max_len, min_length=min_len, do_sample=False)
            chunk_summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            chunk_summaries.append(chunk_summary)
            
        final_summary = ' '.join(chunk_summaries)
        
        # If the transcript was massive (e.g., heavily multi-chunk), do a final summarization pass of the chunks!
        if len(chunk_summaries) > 3:
            print("[ML] Performing macro-summary pass on chunked summaries...")
            inputs = tokenizer("summarize: " + final_summary, return_tensors="pt", max_length=1024, truncation=True)
            summary_ids = model.generate(inputs["input_ids"], max_length=200, min_length=50, do_sample=False)
            final_summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            
        return final_summary
    except Exception as e:
        print(f"[ERROR] Error generating summary chunks: {str(e)}")
        return None

if __name__ == '__main__':
    # Local development server
    app.run(debug=True)