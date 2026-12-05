#!/usr/bin/env python3
"""
Gnani API test — NO pip needed (Python standard library only).

Use this on the laptop if `pip install requests` does not take
(e.g. multiple Pythons installed — pip installs into one, `py`
runs another).

    set GNANI_API_KEY=paste-your-key-here-in-terminal-only   (Windows cmd)
    py gnani_api_test_nopip.py

Never paste the key in chat, in a file, or in the demo video.
Models: Prisma v2.5 STT, Timbre v2.5 TTS (voice Poorvi, Hinglish).
Docs: https://docs.gnani.ai  |  Base: https://api.vachana.ai
"""
import json
import os
import sys
import urllib.request
import urllib.error
import uuid

BASE = "https://api.vachana.ai"
KEY = os.environ.get("GNANI_API_KEY", "").strip()

if not KEY:
    print("ERROR: GNANI_API_KEY env var not set.")
    print('  set GNANI_API_KEY=your-key   (Windows cmd, terminal only, never in chat)')
    sys.exit(1)

HEADERS = {
    "X-API-Key-ID": KEY,
    # Cloudflare (error 1010) blocks Python-urllib's default User-Agent as a
    # bot signature — send a browser User-Agent so the request reaches Gnani.
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}


def test_tts():
    print("\n--- TTS test: Timbre v2.5, voice Poorvi, language hi-en ---")
    body = {
        "text": "Namaste. Aapki notary booking kal subah dus baje ke liye mil gayi hai. Dhanyavaad.",
        "voice": "Poorvi",
        "model": "timbre-v2.5",
        "language": "hi-en",
        "audio_config": {"container": "mp3"},
    }
    req = urllib.request.Request(
        f"{BASE}/api/v1/tts/inference",
        data=json.dumps(body).encode("utf-8"),
        headers={**HEADERS, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
            print("HTTP:", r.status)
            with open("gnani_tts_test.mp3", "wb") as f:
                f.write(data)
            print(f"PASS — wrote gnani_tts_test.mp3 ({len(data)} bytes). Play it to hear Timbre.")
            return True
    except urllib.error.HTTPError as e:
        print("HTTP:", e.code)
        print("FAIL —", e.read().decode("utf-8", "ignore")[:500])
        return False
    except Exception as e:
        print("FAIL —", e)
        return False


def test_stt(path):
    print(f"\n--- STT test: Prisma v2.5, file {path} ---")
    boundary = uuid.uuid4().hex
    with open(path, "rb") as f:
        audio = f.read()
    parts = []
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"language_code\"\r\n\r\nhi-IN\r\n".encode())
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"format\"\r\n\r\ntranscribe\r\n".encode())
    parts.append(
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"audio_file\"; filename=\"{os.path.basename(path)}\"\r\n"
        f"Content-Type: audio/wav\r\n\r\n".encode() + audio + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode())
    body = b"".join(parts)
    req = urllib.request.Request(
        f"{BASE}/stt/v3",
        data=body,
        headers={**HEADERS, "Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print("HTTP:", r.status)
            print("Body:", r.read().decode("utf-8", "ignore")[:800])
            return True
    except urllib.error.HTTPError as e:
        print("HTTP:", e.code)
        print("Body:", e.read().decode("utf-8", "ignore")[:800])
        return False
    except Exception as e:
        print("FAIL —", e)
        return False


if __name__ == "__main__":
    ok_tts = test_tts()
    ok_stt = None
    if len(sys.argv) > 1:
        ok_stt = test_stt(sys.argv[1])
    else:
        print("\nSTT skipped — pass a wav/mp3 file to test it, e.g.:")
        print("  py gnani_api_test_nopip.py recording.wav   (max 30 seconds)")
    print("\nResult: TTS", "PASS" if ok_tts else "FAIL",
          "| STT", ("PASS" if ok_stt else "FAIL") if ok_stt is not None else "skipped")
