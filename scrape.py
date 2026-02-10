from youtube_transcript_api import YouTubeTranscriptApi
import re
import os

def read_lines_from_file(file_path):
    """
    Reads lines from a text file, strips whitespace, and ignores empty lines.
    
    Args:
        file_path (str): Path to the text file.
    
    Returns:
        list[str]: A list of non-empty lines from the file.
    
    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is empty or contains no valid lines.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File '{file_path}' not found.")
    
    with open(file_path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    
    if not lines:
        raise ValueError(f"No valid lines found in file '{file_path}'.")

    return lines

def extract_words(entry):
    """
    Extract words from a transcript entry.
    Removes placeholders and punctuation, then splits into lowercase words.
    """
    text = entry.text  # use attribute access
    
    # Remove placeholders like [\xa0__\xa0]
    text = re.sub(r"\[.*?__.*?\]", "", text)
    
    # Remove punctuation (keep letters and numbers, including Spanish accents)
    text = re.sub(r"[^\w\sáéíóúñü]", "", text)
    
    # Split into words and lowercase them
    words = text.lower().split()
    
    return words

def sort_by_count(word):
    """Helper function to sort words by their count."""
    return word_count[word]

# Read YouTube IDs from file
youtube_id_file = "youtube_Ids.txt"
ignore_file = "ignore.txt"

video_ids = read_lines_from_file(youtube_id_file)
lines_to_ignore = read_lines_from_file(ignore_file)

words_to_ignore = set()
for line_to_ignore in lines_to_ignore:
    for word_to_ignore in line_to_ignore.split(" "):
        words_to_ignore.add(word_to_ignore)

# Initialize structures
fetched_transcripts = []
word_count = dict()
ytt_api = YouTubeTranscriptApi()

# Fetch transcripts
for video_id in video_ids:
    try:
        transcript = ytt_api.fetch(video_id, languages=['es'])
        fetched_transcripts.append(transcript)
    except Exception as e:
        print(f"Error fetching transcript for video ID {video_id}: {e}")

# Count words
for transcript in fetched_transcripts:
    for entry in transcript:
        for word in extract_words(entry):
            if word not in words_to_ignore:
                word_count[word] = word_count.get(word, 0) + 1

# Sort and print
sorted_words = sorted(word_count.keys(), key=sort_by_count, reverse=False)
for word in sorted_words:
    print(f"{word}: {word_count[word]}")
