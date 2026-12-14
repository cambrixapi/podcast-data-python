from __future__ import annotations

import urllib.parse
from typing import Any, Dict, List, Literal, Optional, Sequence, cast

from ._core import DEFAULT_MAX_RETRIES, DEFAULT_TIMEOUT, Core
from ._pagination import Page
from .types import (
    BatchEpisodesResponse,
    BatchPodcastsResponse,
    Category,
    Episode,
    EpisodeSummary,
    EpisodeType,
    ListPodcastEpisodesSort,
    LookupEpisodeResponse,
    LookupPodcastResponse,
    PageMeta,
    Podcast,
    SearchMeta,
    SearchResult,
    SearchSort,
    SearchType,
    Transcript,
)


def _quote(value: str) -> str:
    return urllib.parse.quote(value, safe="")


class Podcasts:
    def __init__(self, core: Core) -> None:
        self._core = core

    def lookup(
        self,
        *,
        feed_url: Optional[str] = None,
        podcast_guid: Optional[str] = None,
        itunes_id: Optional[int] = None,
        feed_id: Optional[str] = None,
    ) -> LookupPodcastResponse:
        """Find a podcast by feed URL, podcast GUID, Apple Podcasts id or feed id. Pass exactly one
        identifier. Returns the same podcast object as podcast detail, always the canonical podcast,
        with meta describing how it matched. Costs one request.

        Args:
            feed_url: An http(s) RSS feed URL. Matched exactly, then against the feed's redirect target,
                then http/https, www and trailing-slash variants, then ignoring letter case when
                that leaves one podcast.
            podcast_guid: The Podcasting 2.0 <podcast:guid>.
            itunes_id: An Apple Podcasts id, the number in an Apple Podcasts link (…/id152249110).
            feed_id: One of our feed ids (`feed_…`), from podcast.feeds.
        """
        response: LookupPodcastResponse = self._core._request(
            "GET",
            "/v1/podcasts/lookup",
            query={
                "feed_url": feed_url,
                "podcast_guid": podcast_guid,
                "itunes_id": itunes_id,
                "feed_id": feed_id,
            },
        )
        return response

    def batch(
        self,
        *,
        ids: Optional[Sequence[str]] = None,
        feed_urls: Optional[Sequence[str]] = None,
        podcast_guids: Optional[Sequence[str]] = None,
        itunes_ids: Optional[Sequence[int]] = None,
    ) -> BatchPodcastsResponse:
        """Get up to 25 podcasts. Send exactly one of ids, feed_urls, podcast_guids or itunes_ids, up
        to 25 items. Each item comes back in request order with a status and the same podcast object
        as podcast detail. Costs one request per call. Starter and above.

        Args:
            ids: Our podcast ids (`pod_…`).
            feed_urls: RSS feed URLs, matched like /v1/podcasts/lookup.
            podcast_guids: Podcasting 2.0 <podcast:guid> values, matched like /v1/podcasts/lookup.
            itunes_ids: Apple Podcasts ids, matched like /v1/podcasts/lookup.
        """
        response: BatchPodcastsResponse = self._core._request(
            "POST",
            "/v1/podcasts/batch",
            body={
                "ids": ids,
                "feed_urls": feed_urls,
                "podcast_guids": podcast_guids,
                "itunes_ids": itunes_ids,
            },
        )
        return response

    def get(self, podcast_id: str) -> Podcast:
        """Get a podcast. Publisher metadata, every feed with its health, and episode statistics for
        one podcast. Costs one request.

        Args:
            podcast_id: Podcast id: `pod_` followed by 26 lowercase Crockford base32 characters.
        """
        body = self._core._request("GET", f"/v1/podcasts/{_quote(podcast_id)}")
        return cast(Podcast, body["data"])

    def list_episodes(
        self,
        podcast_id: str,
        *,
        limit: Optional[int] = None,
        sort: Optional[ListPodcastEpisodesSort] = None,
        cursor: Optional[str] = None,
        published_after: Optional[str] = None,
        published_before: Optional[str] = None,
    ) -> Page[EpisodeSummary, PageMeta]:
        """List the episodes of a podcast. Episodes of one podcast, newest or oldest first, with cursor
        pagination and no depth limit. Merged duplicate episodes are excluded. Costs one request per
        page.

        Args:
            podcast_id: Podcast id: `pod_` followed by 26 lowercase Crockford base32 characters.
            limit: Episodes per page, 1–100. Default 20.
            sort: Default `newest`. Episodes without a publication date come last when sorting newest
                first and first when sorting oldest first.
            cursor: `meta.next_cursor` from the previous page. Only valid with the same podcast, sort
                and date filters.
            published_after: Only episodes published at or after this RFC 3339 time. Undated episodes are
                excluded when any date filter is set.
            published_before: Only episodes published before this RFC 3339 time.
        """

        def fetch(next_cursor: Optional[str]) -> Dict[str, Any]:
            body: Dict[str, Any] = self._core._request(
                "GET",
                f"/v1/podcasts/{_quote(podcast_id)}/episodes",
                query={
                    "limit": limit,
                    "sort": sort,
                    "cursor": next_cursor or cursor,
                    "published_after": published_after,
                    "published_before": published_before,
                },
            )
            return body

        return Page(fetch(None), fetch, cursor)


class Episodes:
    def __init__(self, core: Core) -> None:
        self._core = core

    def lookup(
        self,
        *,
        guid: str,
        podcast_id: Optional[str] = None,
        feed_id: Optional[str] = None,
        feed_url: Optional[str] = None,
    ) -> LookupEpisodeResponse:
        """Find an episode by its GUID. Pass the episode guid and exactly one of podcast_id, feed_id or
        feed_url (GUIDs repeat across podcasts). Returns the same episode object as episode detail.
        Costs one request.

        Args:
            guid: The episode's RSS <guid>.
            podcast_id: Our podcast id (`pod_…`).
            feed_id: Our feed id (`feed_…`).
            feed_url: An http(s) RSS feed URL. Matched exactly, then against the feed's redirect target,
                then http/https, www and trailing-slash variants, then ignoring letter case when
                that leaves one podcast.
        """
        response: LookupEpisodeResponse = self._core._request(
            "GET",
            "/v1/episodes/lookup",
            query={
                "guid": guid,
                "podcast_id": podcast_id,
                "feed_id": feed_id,
                "feed_url": feed_url,
            },
        )
        return response

    def list_latest(
        self,
        *,
        podcast_id: Optional[Sequence[str]] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        language: Optional[Sequence[str]] = None,
        explicit: Optional[bool] = None,
        category: Optional[Sequence[str]] = None,
        published_after: Optional[str] = None,
        published_before: Optional[str] = None,
        duration_min: Optional[int] = None,
        duration_max: Optional[int] = None,
        episode_type: Optional[EpisodeType] = None,
        has_transcript: Optional[bool] = None,
    ) -> Page[EpisodeSummary, PageMeta]:
        """List the latest episodes across podcasts. Newest first, across every podcast or up to 100
        you name, with the same filters as search. Episodes dated more than an hour ahead are left
        out. Costs one request per page.

        Args:
            podcast_id: Only these podcasts, up to 100 pod_ ids. With podcast_id there is no age limit;
                without it, episodes from the last 30 days.
            limit: Episodes per page, 1–100. Default 20.
            cursor: `meta.next_cursor` from the previous page; only valid with the same filters.
                Episodes published while you page do not shift pages.
            language: List of language codes, e.g. ["en", "es"].
            explicit: true: only explicit; false: only not explicit.
            category: List of category slugs from /v1/categories; a parent includes its children.
            published_after: At or after this time. Without podcast_id, no earlier than 30 days ago.
            published_before: Exclusive.
            duration_min: Seconds.
            duration_max: Seconds.
            episode_type: Only episodes of this itunes:episodeType.
            has_transcript: Only episodes with a publisher transcript.
        """

        def fetch(next_cursor: Optional[str]) -> Dict[str, Any]:
            body: Dict[str, Any] = self._core._request(
                "GET",
                "/v1/episodes",
                query={
                    "podcast_id": podcast_id,
                    "limit": limit,
                    "cursor": next_cursor or cursor,
                    "language": language,
                    "explicit": explicit,
                    "category": category,
                    "published_after": published_after,
                    "published_before": published_before,
                    "duration_min": duration_min,
                    "duration_max": duration_max,
                    "episode_type": episode_type,
                    "has_transcript": has_transcript,
                },
            )
            return body

        return Page(fetch(None), fetch, cursor)

    def batch(self, *, ids: Sequence[str]) -> BatchEpisodesResponse:
        """Get up to 25 episodes. Up to 25 episode ids. Each comes back in request order with a status
        and the same episode object as episode detail. Costs one request per call. Starter and
        above.

        Args:
            ids: Our episode ids (`ep_…`).
        """
        response: BatchEpisodesResponse = self._core._request(
            "POST",
            "/v1/episodes/batch",
            body={
                "ids": ids,
            },
        )
        return response

    def get(self, episode_id: str) -> Episode:
        """Get an episode. One episode with its podcast summary, people, funding, alternate media,
        chapters link and transcript metadata. Costs one request.

        Args:
            episode_id: Episode id: `ep_` followed by 26 lowercase Crockford base32 characters.
        """
        body = self._core._request("GET", f"/v1/episodes/{_quote(episode_id)}")
        return cast(Episode, body["data"])


class Categories:
    def __init__(self, core: Core) -> None:
        self._core = core

    def list(self) -> List[Category]:
        """List categories. Every category slug that podcasts carry and the category filters accept.
        Needs an API key; not billed.
        """
        body = self._core._request("GET", "/v1/categories")
        return cast(List[Category], body["data"])


class Transcripts:
    def __init__(self, core: Core) -> None:
        self._core = core

    def get(
        self,
        transcript_id: str,
        *,
        include: Optional[Literal["segments"]] = None,
    ) -> Transcript:
        """Get a transcript. Transcript metadata, and with include=segments its parsed text with
        timings and speakers. Costs one request.

        Args:
            transcript_id: Transcript id: `tr_` followed by 26 lowercase Crockford base32 characters.
            include: `segments` returns the parsed text.
        """
        body = self._core._request(
            "GET",
            f"/v1/transcripts/{_quote(transcript_id)}",
            query={
                "include": include,
            },
        )
        return cast(Transcript, body["data"])


class PodcastDataAPI(Core):
    """PodcastDataAPI client. Create one and reuse it.
    """

    podcasts: Podcasts
    episodes: Episodes
    categories: Categories
    transcripts: Transcripts

    def __init__(
        self,
        *,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
    ) -> None:
        """Create a client. api_key defaults to the PODCASTDATA_API_KEY environment variable. timeout
        is in seconds per attempt. max_retries applies to connection errors, timeouts, 408, 429
        (except quota_exceeded) and 5xx responses.
        """
        super().__init__(api_key=api_key, base_url=base_url, timeout=timeout, max_retries=max_retries)
        self.podcasts = Podcasts(self)
        self.episodes = Episodes(self)
        self.categories = Categories(self)
        self.transcripts = Transcripts(self)

    def search(
        self,
        *,
        q: str,
        type: Optional[SearchType] = None,
        only_in: Optional[Sequence[str]] = None,
        sort: Optional[SearchSort] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        language: Optional[Sequence[str]] = None,
        explicit: Optional[bool] = None,
        category: Optional[Sequence[str]] = None,
        published_after: Optional[str] = None,
        published_before: Optional[str] = None,
        duration_min: Optional[int] = None,
        duration_max: Optional[int] = None,
        episode_type: Optional[EpisodeType] = None,
        has_transcript: Optional[bool] = None,
        podcast_id: Optional[Sequence[str]] = None,
        exclude_podcast_id: Optional[Sequence[str]] = None,
        unique_podcasts: Optional[bool] = None,
        episode_count_min: Optional[int] = None,
        episode_count_max: Optional[int] = None,
        active: Optional[bool] = None,
    ) -> Page[SearchResult, SearchMeta]:
        """Search podcasts or episodes. Full-text search with filters. Results are the same objects as
        detail plus `highlight`; podcast names are spelling-corrected. Costs one request, including
        zero results. Search has its own rate limit, shared by all your keys, on top of the per-key
        limit.

        Args:
            q: Search text. Every word must match; if nothing does, about 60% of the words must
                (meta.matched says which). Quote "a phrase" to require it.
            type: Default episode. One type per call. To find episodes with a person, search episodes
                for their name, e.g. q="jane doe".
            only_in: List of fields to search. Episodes: title, description, people. Podcasts: title,
                author, people. Default: all. Applies to type=episode,podcast; any other type
                returns 400 unsupported_parameter.
            sort: Default relevance. Applies to type=episode,podcast; any other type returns 400
                unsupported_parameter.
            limit: Results per page, 1–100. Default 20. Results end at 1,000 deep.
            cursor: `meta.next_cursor` from the previous page; only valid for the same search.
            language: List of language codes, e.g. ["en", "es"]. Applies to type=episode,podcast; any
                other type returns 400 unsupported_parameter.
            explicit: true: only explicit; false: only not explicit. Applies to type=episode,podcast; any
                other type returns 400 unsupported_parameter.
            category: List of category slugs from /v1/categories. Applies to type=episode,podcast; any
                other type returns 400 unsupported_parameter.
            published_after: Episodes: published at or after. Podcasts: latest episode at or after. Applies to
                type=episode,podcast; any other type returns 400 unsupported_parameter.
            published_before: Exclusive. Applies to type=episode,podcast; any other type returns 400
                unsupported_parameter.
            duration_min: Seconds. Applies to type=episode; any other type returns 400 unsupported_parameter.
            duration_max: Seconds. Applies to type=episode; any other type returns 400 unsupported_parameter.
            episode_type: Only episodes of this itunes:episodeType. Applies to type=episode; any other type
                returns 400 unsupported_parameter.
            has_transcript: Only episodes with a publisher transcript. Applies to type=episode; any other type
                returns 400 unsupported_parameter.
            podcast_id: Only these podcasts, up to 5 pod_ ids. Applies to type=episode; any other type
                returns 400 unsupported_parameter.
            exclude_podcast_id: Not these podcasts, up to 5 pod_ ids. Applies to type=episode; any other type
                returns 400 unsupported_parameter.
            unique_podcasts: At most one episode per podcast. Applies to type=episode; any other type returns 400
                unsupported_parameter.
            episode_count_min: Podcasts with at least this many episodes. Applies to type=podcast; any other type
                returns 400 unsupported_parameter.
            episode_count_max: Podcasts with at most this many episodes. Applies to type=podcast; any other type
                returns 400 unsupported_parameter.
            active: Only podcasts whose feed currently works. Applies to type=podcast; any other type
                returns 400 unsupported_parameter.
        """

        def fetch(next_cursor: Optional[str]) -> Dict[str, Any]:
            body: Dict[str, Any] = self._request(
                "GET",
                "/v1/search",
                query={
                    "q": q,
                    "type": type,
                    "only_in": only_in,
                    "sort": sort,
                    "limit": limit,
                    "cursor": next_cursor or cursor,
                    "language": language,
                    "explicit": explicit,
                    "category": category,
                    "published_after": published_after,
                    "published_before": published_before,
                    "duration_min": duration_min,
                    "duration_max": duration_max,
                    "episode_type": episode_type,
                    "has_transcript": has_transcript,
                    "podcast_id": podcast_id,
                    "exclude_podcast_id": exclude_podcast_id,
                    "unique_podcasts": unique_podcasts,
                    "episode_count_min": episode_count_min,
                    "episode_count_max": episode_count_max,
                    "active": active,
                },
            )
            return body

        return Page(fetch(None), fetch, cursor)
