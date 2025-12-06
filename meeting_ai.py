

import subprocess

# ----------------------- FUNCTION: CALL LOCAL LLM -----------------------
def ask_local_llm(prompt_text, model="llama3"):
    """
    Sends a prompt to the local Ollama model and returns the generated text.
    
    Parameters:
    - prompt_text: str, the text you want the model to process
    - model: str, the local model name (default 'llama3')
    
    Returns:
    - str: model's output
    """
    command = ["ollama", "run", model, prompt_text]  # Ollama command (new CLI syntax)
    try:
        # Run the command and capture the output in UTF-8 to avoid encoding errors on Windows
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=120,
            encoding="utf-8"
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print("[ERROR] Ollama returned an error:", e.stderr)
        return ""
    except Exception as e:
        print("[ERROR] Unexpected error:", str(e))
        return ""

# ----------------------- FUNCTION: SPLIT TRANSCRIPT -----------------------
def chunk_transcript(transcript, max_length=1000):
    """
    Breaks a long transcript into smaller pieces so the model can process it.

    - Splits by line
    - Accumulates lines until the chunk reaches max_length
    """
    lines = [line.strip() for line in transcript.splitlines() if line.strip()]
    chunks = []
    current_chunk = []
    current_len = 0

    for line in lines:
        line_len = len(line) + 1  # +1 for newline character
        if current_len + line_len <= max_length:
            current_chunk.append(line)
            current_len += line_len
        else:
            chunks.append("\n".join(current_chunk))
            current_chunk = [line]
            current_len = line_len

    if current_chunk:
        chunks.append("\n".join(current_chunk))

    return chunks

# ----------------------- HELPER: JOIN CHUNKS -----------------------
def join_chunks(chunks):
    """
    Joins all chunks into one string with a double newline between them.
    """
    return "\n\n".join(chunks)

# ----------------------- TASK FUNCTIONS -----------------------
def summarize_meeting(chunks):
    prompt = f"Summarize this meeting in 6–8 sentences:\n\n{join_chunks(chunks)}"
    return ask_local_llm(prompt)

def key_discussion_points(chunks):
    prompt = f"List the main discussion points as bullet points:\n\n{join_chunks(chunks)}"
    return ask_local_llm(prompt)

def decisions_made(chunks):
    prompt = f"List only decisions made in the meeting. If none, reply 'No decisions found.'\n\n{join_chunks(chunks)}"
    return ask_local_llm(prompt)

def action_items(chunks):
    prompt = f"Extract action items in this format: Task | Owner | Deadline\n\n{join_chunks(chunks)}"
    return ask_local_llm(prompt)

def timeline_summary(chunks):
    prompt = f"Provide a short timeline summary: Beginning, Middle, End.\n\n{join_chunks(chunks)}"
    return ask_local_llm(prompt)

def ambiguous_lines(chunks):
    prompt = f"Identify any unclear or ambiguous lines. Return only those lines.\n\n{join_chunks(chunks)}"
    return ask_local_llm(prompt)

# ----------------------- MAIN FUNCTION -----------------------
def main():
    print("Paste your meeting transcript. Type END on a new line when finished:")
    transcript_lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        transcript_lines.append(line)

    transcript = "\n".join(transcript_lines).strip()
    if not transcript:
        print("[INFO] No transcript provided. Exiting.")
        return

    print("\n[INFO] Splitting transcript into manageable chunks...")
    chunks = chunk_transcript(transcript, max_length=1000)

    print("\n===== SUMMARY =====")
    print(summarize_meeting(chunks))

    print("\n===== KEY DISCUSSION POINTS =====")
    print(key_discussion_points(chunks))

    print("\n===== DECISIONS =====")
    print(decisions_made(chunks))

    print("\n===== ACTION ITEMS =====")
    print(action_items(chunks))

    print("\n===== TIMELINE SUMMARY =====")
    print(timeline_summary(chunks))

    print("\n===== AMBIGUOUS/UNCLEAR SECTIONS =====")
    print(ambiguous_lines(chunks))

if __name__ == "__main__":
    main()
