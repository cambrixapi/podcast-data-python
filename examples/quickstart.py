import math
import sys
from typing import Optional

from cambrixapi_podcast_data import APIError, PodcastDataAPI

query = sys.argv[1] if len(sys.argv) > 1 else "history"
client = PodcastDataAPI()


def clock(seconds: Optional[float]) -> str:
    if seconds is None:
        return "--:--"
    whole = math.floor(seconds)
    return f"{whole // 60:02d}:{whole % 60:02d}"


def main() -> None:
    results = client.search(q=query, type="episode", has_transcript=True, limit=10)
    for result in results.data:
        episode = client.episodes.get(result["id"])
        available = next((item for item in episode["transcripts"] if item["status"] == "available"), None)
        if available is None:
            continue

        podcast = client.podcasts.get(episode["podcast_id"])
        print(f"Podcast: {podcast['title'] or '(untitled)'} ({podcast['id']})")
        latest = client.podcasts.list_episodes(podcast["id"], limit=5)
        print("Latest episodes:")
        for item in latest.data:
            published = item["published_at"]
            print(f"  {published[:10] if published else 'undated'}  {item['title'] or '(untitled)'}")

        transcript = client.transcripts.get(available["id"], include="segments")
        print(f"Transcript of \"{episode['title'] or '(untitled)'}\":")
        for segment in (transcript.get("segments") or [])[:5]:
            print(f"  [{clock(segment['start_seconds'])}] {segment['text']}")
        return
    print(f'No episode with transcript text found for "{query}".')


try:
    main()
except APIError as error:
    print(f"API error {error.status} {error.code or ''}: {error.message}", file=sys.stderr)
    sys.exit(1)
