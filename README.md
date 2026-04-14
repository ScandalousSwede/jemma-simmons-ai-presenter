# jemma-simmons-ai-presenter

A slide-aware real-time AI co-presenter built for a Nutritional Genomics class presentation. GPT-4o + Whisper + ElevenLabs TTS, with PowerPoint parsing, domain knowledge grounding, and voice command control.

## What It Does

Jemma Simmons is a co-presenter that runs alongside a live presentation and responds to questions or natural pauses. She knows which slide is currently active, has a domain knowledge base (nutrigenomics: CYP1A2, MTHFR, SNP interpretation), listens for voice input via Whisper, and responds in a British female voice via ElevenLabs.

The system was built for a single real-world use case: a student presentation on Nutritional Genomics where having an AI that could answer follow-up questions about specific enzymes and genetic variants would demonstrate the practical application of AI in scientific communication.

## Architecture (7 Modules)

```
main.py
  │
  ├── presentation.py   # PowerPoint parser — tracks current slide index,
  │                     # extracts text + speaker notes per slide
  ├── brain.py          # GPT-4o integration — maintains conversation history,
  │                     # injects current slide context + knowledge base
  ├── speech.py         # Whisper (OpenAI) — continuous mic capture,
  │                     # voice activity detection, transcription
  ├── tts.py            # ElevenLabs TTS — British female voice,
  │                     # with pyttsx3 fallback if API unavailable
  ├── audio.py          # PyAudio stream management, device selection,
  │                     # buffer management
  ├── config.py         # Configuration loader (.env + config.json)
  └── presenter.py      # Orchestrator — coordinates all modules,
                        # handles keyboard events (arrow keys, Ctrl+P)
```

## Key Features

**Slide awareness:** Parses the `.pptx` file on startup and tracks which slide is active via keyboard events. Every GPT-4o prompt includes the current slide's text and speaker notes as context.

**Knowledge base grounding:** `knowledge_base.json` contains structured domain knowledge (enzyme functions, SNP interpretations, clinical significance). Injected into system prompt to prevent hallucination on domain-specific questions.

**Voice command control:**
- Right/Left Arrow: advance or reverse slides
- Space: toggle mute
- Ctrl+P: Elevator Pitch Mode (structured 60-second demo sequence)
- Esc: exit

**Anti-interruption system:** Jemma doesn't respond while she's speaking — the audio playback lock prevents feedback loops.

**Context persistence:** Conversation history saved to `presentation_context.json` so the session can be resumed or reviewed after the presentation.

## What Failed (and Why It Matters)

The system was not demo-ready on the day of the presentation. The failure mode: PyAudio buffer starvation under real-time conditions — the audio capture stream was consuming ~3 seconds of audio, then stalling while waiting for Whisper transcription + GPT-4o response + ElevenLabs TTS generation to complete. The total round-trip (capture → transcribe → generate → speak) was 4–7 seconds, which is too slow for natural conversational response.

The architectural lesson: real-time audio requires either a dedicated thread pool for each stage of the pipeline (capture, transcribe, generate, speak), or a streaming API for each component. Using synchronous calls in sequence is insufficient for latency requirements under 3 seconds.

This failure directly informed later work on hardware control latency in the MiKoBots robot system — the same "synchronous pipeline stalls at the slowest stage" problem appears in motor command sequences and was a known risk from this experience.

## Stack

- **GPT-4o** (OpenAI) — conversational reasoning + slide context
- **Whisper** (OpenAI) — speech-to-text
- **ElevenLabs** — text-to-speech, British female voice (Charlotte)
- **pyttsx3** — TTS fallback
- **PyAudio** — microphone capture
- **python-pptx** — PowerPoint parsing
- **keyboard** — hotkey handling

## Setup

```bash
pip install -r requirements.txt
```

Create `.env`:
```
OPENAI_API_KEY=your-key
ELEVENLABS_API_KEY=your-key
```

Run:
```bash
python main.py --presentation path/to/your/slides.pptx
python main.py --list-devices      # list audio devices
python main.py --device 2          # specify mic by index
python main.py --test              # run without audio capture
```

## Project Context

This is part of a 3-year AI assistant development arc (Feb 2023 → Feb 2026) that progressed from a GPT-3.5 home assistant to multi-agent coordination systems. The real-time latency problem encountered here is documented in the project history and explicitly referenced in later architectural decisions.
