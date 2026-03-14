# summarizer.py - NLP Summarization Logic
# Uses Sumy library for extractive text summarization

from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer
from sumy.summarizers.luhn import LuhnSummarizer
from sumy.summarizers.lex_rank import LexRankSummarizer
import nltk
import math

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('stopwords', quiet=True)

print("Summarizer ready!")


def get_sentence_count(text, length):
    """
    Determines how many sentences to include in summary
    based on user preference and text length.
    """
    total_sentences = len(text.split('.'))

    length_ratios = {
        "short":    0.10,
        "medium":   0.25,
        "detailed": 0.40,
    }

    ratio = length_ratios.get(length, 0.25)
    count = max(3, int(total_sentences * ratio))

    # Cap at reasonable limits
    limits = {
        "short":    5,
        "medium":   10,
        "detailed": 20,
    }
    return min(count, limits.get(length, 10))


def calculate_stats(original_text, summary_text):
    """
    Calculates statistics to display on the frontend.
    """
    original_words = len(original_text.split())
    summary_words  = len(summary_text.split())

    # Avoid division by zero
    if original_words == 0:
        return {}

    # Average reading speed is 200 words per minute
    original_read_time = max(1, math.ceil(original_words / 200))
    summary_read_time  = max(1, math.ceil(summary_words  / 200))
    time_saved         = max(0, original_read_time - summary_read_time)

    compression = round((1 - summary_words / original_words) * 100, 1)

    return {
        "original_words":    original_words,
        "summary_words":     summary_words,
        "original_read_time": original_read_time,
        "summary_read_time":  summary_read_time,
        "time_saved":         time_saved,
        "compression":        compression
    }


def summarize_text(text, length="medium"):
    """
    Main summarization function.

    Parameters:
        text   - the input text to summarize
        length - "short", "medium", or "detailed"

    Returns:
        dict with summary and stats
    """

    text = text.strip()

    # Validate minimum length
    if len(text.split()) < 50:
        return {
            "success": False,
            "error": "Text is too short. Please enter at least 50 words."
        }

    try:
        # Parse the text
        parser     = PlaintextParser.from_string(text, Tokenizer("english"))

        # Use LexRank - best for articles and long text
        summarizer = LexRankSummarizer()

        # Get number of sentences based on length preference
        sentence_count = get_sentence_count(text, length)

        # Generate summary
        summary_sentences = summarizer(parser.document, sentence_count)

        # Join sentences into final summary
        summary = " ".join(str(s) for s in summary_sentences)

        if not summary:
            return {
                "success": False,
                "error": "Could not generate summary. Please try with different text."
            }

        # Calculate stats
        stats = calculate_stats(text, summary)

        return {
            "success": True,
            "summary": summary,
            "stats":   stats
        }

    except Exception as e:
        return {
            "success": False,
            "error": f"Summarization failed: {str(e)}"
        }