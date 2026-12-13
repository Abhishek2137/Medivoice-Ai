import os
from pathlib import Path


def transcribe_audio(audio_path: str | Path) -> str:
	api_key = os.getenv("GEMINI_API_KEY", "").strip()
	if not api_key:
		raise RuntimeError(
			"Speech transcription is not configured. Set GEMINI_API_KEY."
		)

	try:
		from google import genai
		from google.genai import types
	except ImportError as error:
		raise RuntimeError(
			"Speech transcription is not configured. Install google-genai first."
		) from error

	path = Path(audio_path)
	mime_types = {
		".webm": "audio/webm",
		".wav": "audio/wav",
		".mp3": "audio/mpeg",
		".m4a": "audio/mp4",
		".mp4": "audio/mp4",
		".ogg": "audio/ogg",
	}
	mime_type = mime_types.get(path.suffix.lower(), "audio/webm")
	model = os.getenv("GEMINI_TRANSCRIPTION_MODEL", "gemini-2.5-flash")
	language = os.getenv("GEMINI_TRANSCRIPTION_LANGUAGE", "English")

	client = genai.Client(api_key=api_key)
	response = client.models.generate_content(
		model=model,
		contents=[
			types.Part.from_bytes(data=path.read_bytes(), mime_type=mime_type),
			(
				f"Transcribe this healthcare appointment booking audio exactly in {language}. "
				"Return only the spoken transcript, with no commentary or formatting."
			),
		],
	)

	text = (response.text or "").strip()
	if not text:
		raise RuntimeError("Gemini returned an empty speech transcription.")
	return text
