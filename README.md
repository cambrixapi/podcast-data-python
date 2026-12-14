# PodcastDataAPI Python library

The official client for [PodcastDataAPI](https://podcastdataapi.com): podcast and episode metadata from publishers' RSS feeds, transcripts, and full-text search. Typed, no dependencies.

API documentation: [podcastdataapi.com/documentation](https://podcastdataapi.com/documentation).

## Requirements

Python 3.9 or newer.

## Install

```sh
pip install cambrixapi-podcast-data
```

## Usage

```python
import os
from cambrixapi_podcast_data import PodcastDataAPI

client = PodcastDataAPI(api_key=os.environ["PODCASTDATA_API_KEY"])

results = client.search(q="gardening", type="podcast", language=["en"], limit=5)
for result in results.data:
    print(result["id"], result["title"])

if results.data:
    podcast = client.podcasts.get(results.data[0]["id"])
    for episode in client.podcasts.list_episodes(podcast["id"], limit=100):
        print(episode["published_at"], episode["title"])
```

Get a key at [podcastdataapi.com](https://podcastdataapi.com).

## Example

[`examples/`](https://github.com/cambrixapi/podcast-data-python/tree/main/examples) has a complete program that finds an episode with transcript text, then prints its podcast, the podcast's latest episodes and the start of the transcript, with the steps to run it.

## Configuration

| Argument | Default | Description |
|---|---|---|
| `api_key` | the `PODCASTDATA_API_KEY` environment variable | Your API key. Creating a client without one raises `ValueError`. |
| `base_url` | `https://api.podcastdataapi.com` | Where requests go. |
| `timeout` | `60.0` | Seconds per attempt, including reading the response. Must be positive. |
| `max_retries` | `2` | See [Retries and timeouts](#retries-and-timeouts). |

The client uses the standard library's `urllib`, so it honours the `HTTPS_PROXY`, `HTTP_PROXY` and `NO_PROXY` environment variables. They are read when the library is imported, so set them before your program starts.

## Methods

| Method | Endpoint | Description | Returns |
|---|---|---|---|
| `client.podcasts.lookup()` | `GET /v1/podcasts/lookup` | Find a podcast by feed URL, podcast GUID, Apple Podcasts id or feed id | the full body (`data`, `meta`) |
| `client.episodes.lookup()` | `GET /v1/episodes/lookup` | Find an episode by its GUID | the full body (`data`, `meta`) |
| `client.search()` | `GET /v1/search` | Search podcasts or episodes | a `Page` (`data`, `meta`) |
| `client.episodes.list_latest()` | `GET /v1/episodes` | List the latest episodes across podcasts | a `Page` (`data`, `meta`) |
| `client.categories.list()` | `GET /v1/categories` | List categories | `data` only |
| `client.podcasts.batch()` | `POST /v1/podcasts/batch` | Get up to 25 podcasts | the full body (`data`, `meta`) |
| `client.episodes.batch()` | `POST /v1/episodes/batch` | Get up to 25 episodes | the full body (`data`, `meta`) |
| `client.podcasts.get()` | `GET /v1/podcasts/{podcast_id}` | Get a podcast | `data` only |
| `client.podcasts.list_episodes()` | `GET /v1/podcasts/{podcast_id}/episodes` | List the episodes of a podcast | a `Page` (`data`, `meta`) |
| `client.episodes.get()` | `GET /v1/episodes/{episode_id}` | Get an episode | `data` only |
| `client.transcripts.get()` | `GET /v1/transcripts/{transcript_id}` | Get a transcript | `data` only |

`get` and `categories.list` return the response's `data`. `lookup` and `batch` return the whole `{"data", "meta"}` body, because `meta` says how the podcast matched or how many ids were found. `search` and the other list methods return a `Page` (see [Pagination](#pagination)). Parameters and fields use the API's names (`published_after`, `next_cursor`). Responses are plain dictionaries typed with `TypedDict` (see `cambrixapi_podcast_data.types`), so editors and type checkers know every field. Dates are ISO 8601 strings.

## Pagination

List methods return a `Page`. Iterate it to walk every item across pages:

```python
page = client.episodes.list_latest(limit=50)
print(len(page.data), page.meta["next_cursor"])
if page.has_next_page():
    next_page = page.next_page()
    print(len(next_page.data))

for episode in client.episodes.list_latest(podcast_id=["pod_1bq07deps8apcrat3yktp3p5hn"]):
    print(episode["title"])
```

`next_page()` raises `ValueError` when there is no next page.

## Errors

Every error from a request is a `PodcastDataAPIError`. An error response raises a subclass of `APIError` with `status`, `code` (e.g. `podcast_not_found`), `message`, `param` (the parameter at fault, on 400), `candidates` (the matching podcasts, on `ambiguous_identifier`) and `headers` (lowercase names); a success response that is not valid JSON raises `APIError` itself:

| Status | Error |
|---|---|
| 400 | `BadRequestError` |
| 401 | `AuthenticationError` |
| 403 | `PermissionDeniedError` |
| 404 | `NotFoundError` |
| 409 | `ConflictError` |
| 429 | `RateLimitError` |
| 5xx | `InternalServerError` |
| no response | `APIConnectionError`, `APITimeoutError` (a subclass of `APIConnectionError`) |

```python
from cambrixapi_podcast_data import NotFoundError

try:
    client.podcasts.get("pod_00000000000000000000000000")
except NotFoundError as error:
    print(error.code)
```

## Retries and timeouts

Connection errors, timeouts, `408`, `429` (except `quota_exceeded`) and 5xx responses are retried 2 times with exponential backoff. When the API sends `Retry-After`, the client waits that long; if it asks for more than 60 seconds, the error is raised at once instead. `timeout` is in seconds and covers each whole attempt, including reading the response (default 60). A merged podcast, episode or transcript (`308`) is followed once to its canonical id on the same host.

```python
client = PodcastDataAPI(max_retries=5, timeout=20.0)
```

## Versioning

Semantic versioning: new API fields and endpoints are minor releases. See the [changelog](https://github.com/cambrixapi/podcast-data-python/blob/main/CHANGELOG.md).

## Contributing

This library is generated from the [PodcastDataAPI OpenAPI file](https://api.podcastdataapi.com/openapi.yaml), so changes are made in the generator rather than here. Report bugs and ask for features in [issues](https://github.com/cambrixapi/podcast-data-python/issues); see [CONTRIBUTING.md](https://github.com/cambrixapi/podcast-data-python/blob/main/CONTRIBUTING.md).

## Security

See [SECURITY.md](https://github.com/cambrixapi/podcast-data-python/blob/main/SECURITY.md).
