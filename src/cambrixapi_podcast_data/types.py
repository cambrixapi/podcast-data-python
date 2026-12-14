from __future__ import annotations

from typing import List, Literal, Optional, TypedDict, Union


PodcastType = Literal["episodic", "serial"]

PodcastProvenance = Literal["real", "copy", "junk"]

FeedStatus = Literal["active", "failing", "inactive"]

LookupMatch = Literal["feed_url", "final_url", "normalized_feed_url", "podcast_guid", "itunes_id", "feed_id", "podcast_id"]

EpisodeType = Literal["full", "trailer", "bonus"]

TranscriptSummaryKind = Literal["transcript", "captions"]

TranscriptSummaryStatus = Literal["available", "pending", "unavailable"]

SearchType = Literal["episode", "podcast"]

SearchSort = Literal["relevance", "newest"]

SearchMetaMatched = Literal["all_words", "most_words", "corrected"]

PodcastBatchItemStatus = Literal["found", "not_found", "ambiguous"]

EpisodeBatchItemStatus = Literal["found", "not_found"]

ListPodcastEpisodesSort = Literal["newest", "oldest"]


class LookupPodcastResponse(TypedDict):
    data: Podcast
    meta: LookupPodcastResponseMeta


class Podcast(TypedDict):
    id: str
    object: Literal["podcast"]
    title: Optional[str]
    subtitle: Optional[str]
    description: Optional[str]
    """Plain text; publisher HTML is removed.
    """
    language: Optional[str]
    """Primary BCP-47 language subtag.
    """
    explicit: Optional[bool]
    type: Optional[PodcastType]
    is_complete: bool
    """True when the feed declares that no more episodes will be published.
    """
    website_url: Optional[str]
    author_name: Optional[str]
    owner_name: Optional[str]
    owner_email: Optional[str]
    """Contact email the publisher declares in the feed (itunes:owner). Paid plans only; null on
    Free. Shared hosting placeholder addresses are null on every plan.
    """
    copyright: Optional[str]
    artwork: Optional[PodcastArtwork]
    identifiers: PodcastIdentifiers
    provenance: PodcastProvenance
    """Whether this is the publisher's own podcast. `real`: the publisher's podcast, or no evidence
    otherwise. `copy`: the same title and episodes as an earlier, better established podcast,
    such as a re-upload by someone else or a feed the publisher replaced; `duplicate_of` names
    that podcast. `junk`: no playable audio, or placeholder episode titles. Copies and junk are
    left out of search and /v1/episodes; this object and its episode list still work.
    """
    duplicate_of: Optional[str]
    """Set when `provenance` is `copy`: the id of the podcast this one copies.
    """
    categories: List[CategorySummary]
    people: List[PodcastPerson]
    """People the publisher declares with Podcasting 2.0 <podcast:person> tags. Empty when the feed
    declares none, which is common for large commercial shows; hosts are not inferred from
    descriptions.
    """
    funding: List[PodcastFundingItem]
    feeds: List[Feed]
    """Every RSS feed resolved to this podcast, primary first, including feeds of podcasts merged
    into it.
    """
    episode_stats: PodcastEpisodeStats
    """Counted the same way as the episode list. Podcast responses are cached for up to 5 minutes,
    so right after an episode becomes visible the list can be ahead.
    """


class PodcastArtwork(TypedDict):
    url: str
    source: Literal["publisher"]


class PodcastIdentifiers(TypedDict):
    podcast_guid: Optional[str]
    itunes_id: Optional[int]
    """Apple Podcasts id of one of the podcast's feeds (primary first), from public podcast
    directories.
    """


class CategorySummary(TypedDict):
    slug: str
    name: str
    parent_slug: Optional[str]


class PodcastPerson(TypedDict):
    id: str
    name: str
    role: str
    """Podcasting 2.0 role, for example host or guest.
    """
    group: str
    """Podcasting 2.0 group, for example cast or writing.
    """


class PodcastFundingItem(TypedDict):
    url: str
    message: Optional[str]


class Feed(TypedDict):
    id: str
    object: Literal["feed"]
    podcast_id: str
    url: str
    primary: bool
    status: FeedStatus
    last_checked_at: Optional[str]
    consecutive_failures: int


class PodcastEpisodeStats(TypedDict):
    """Counted the same way as the episode list. Podcast responses are cached for up to 5 minutes,
    so right after an episode becomes visible the list can be ahead.
    """
    total: int
    """Every undated episode plus every dated one up to an hour ahead, as the episode list returns
    them.
    """
    first_published_at: Optional[str]
    latest_published_at: Optional[str]
    """Newest dated episode, ignoring episodes dated more than an hour ahead.
    """
    latest_episode_id: Optional[str]
    """The episode at latest_published_at.
    """


class LookupPodcastResponseMeta(TypedDict):
    matched_by: LookupMatch
    matched_feed_id: Optional[str]
    """The feed that matched; null for podcast_guid matches on the podcast itself.
    """


class LookupEpisodeResponse(TypedDict):
    data: Episode
    meta: LookupEpisodeResponseMeta


class Episode(TypedDict):
    id: str
    object: Literal["episode"]
    podcast_id: str
    podcast: PodcastSummary
    guid: str
    """The publisher's RSS GUID for the episode. When the feed gives the episode none, its audio
    URL, as Apple Podcasts uses.
    """
    title: Optional[str]
    subtitle: Optional[str]
    description: Optional[str]
    """Full description as plain text; publisher HTML is removed.
    """
    published_at: Optional[str]
    duration_seconds: Optional[int]
    explicit: Optional[bool]
    type: Optional[EpisodeType]
    """itunes:episodeType; `full` when the feed omits it, null for values outside the spec.
    """
    season_number: Optional[int]
    episode_number: Optional[int]
    website_url: Optional[str]
    artwork_url: Optional[str]
    """Episode artwork; null when the episode has none of its own.
    """
    media: Optional[EpisodeMedia]
    feed_id: str
    """The feed whose values this episode currently reflects.
    """
    author_name: Optional[str]
    people: List[PodcastPerson]
    """People the publisher declares on this episode with <podcast:person> tags.
    """
    funding: List[PodcastFundingItem]
    alternate_media: List[EpisodeAlternateMediaItem]
    chapters: Optional[EpisodeChapters]
    """The publisher's chapters file (Podcasting 2.0 JSON chapters).
    """
    transcripts: List[TranscriptSummary]
    """Publisher transcripts. Metadata only; the text is served by the transcript endpoint.
    """


class PodcastSummary(TypedDict):
    """Enough of the podcast to display an episode without another call.
    """
    id: str
    title: Optional[str]
    author_name: Optional[str]
    artwork_url: Optional[str]


class EpisodeMedia(TypedDict):
    url: str
    type: Optional[str]
    length_bytes: Optional[int]


class EpisodeAlternateMediaItem(TypedDict):
    url: str
    type: str
    length_bytes: Optional[int]
    bitrate: Optional[int]
    height: Optional[int]
    language: Optional[str]
    default: Optional[bool]


class EpisodeChapters(TypedDict):
    """The publisher's chapters file (Podcasting 2.0 JSON chapters).
    """
    url: str
    type: str


class TranscriptSummary(TypedDict):
    id: str
    language: str
    kind: TranscriptSummaryKind
    status: TranscriptSummaryStatus
    """available: parsed text can be fetched from the transcript endpoint. pending: not fetched or
    parsed yet, or being retried. unavailable: unsupported format or blocked.
    """
    sources: List[TranscriptSummarySourcesItem]
    """Every transcript URL the publisher declared for this transcript, across its feeds, without
    duplicates and sorted by URL. Declared links are not re-validated and may no longer resolve.
    """


class TranscriptSummarySourcesItem(TypedDict):
    url: str
    type: Optional[str]
    """MIME type exactly as the publisher declared it, e.g. text/vtt.
    """


class LookupEpisodeResponseMeta(TypedDict):
    matched_by: Literal["guid"]
    podcast_matched_by: LookupMatch


class SearchResponse(TypedDict):
    data: List[SearchResult]
    """One type per response, chosen by `type`; each item says which with `object`.
    """
    meta: SearchMeta


class EpisodeSearchResult(TypedDict):
    id: str
    object: Literal["episode"]
    podcast_id: str
    podcast: PodcastSummary
    guid: str
    """The publisher's RSS GUID for the episode. When the feed gives the episode none, its audio
    URL, as Apple Podcasts uses.
    """
    title: Optional[str]
    subtitle: Optional[str]
    description: Optional[str]
    """Full description as plain text; publisher HTML is removed.
    """
    published_at: Optional[str]
    duration_seconds: Optional[int]
    explicit: Optional[bool]
    type: Optional[EpisodeType]
    """itunes:episodeType; `full` when the feed omits it, null for values outside the spec.
    """
    season_number: Optional[int]
    episode_number: Optional[int]
    website_url: Optional[str]
    artwork_url: Optional[str]
    """Episode artwork; null when the episode has none of its own.
    """
    media: Optional[EpisodeMedia]
    highlight: EpisodeSearchResultHighlight


class EpisodeSearchResultHighlight(TypedDict):
    title: Optional[str]
    """HTML-escaped text with matched words wrapped in <em>; safe to insert as HTML. Null when this
    field did not match.
    """
    description: Optional[str]
    """An excerpt of about 240 characters around the first match, HTML-escaped with <em> marks;
    falls back to the start of the description.
    """


class PodcastSearchResult(TypedDict):
    id: str
    object: Literal["podcast"]
    title: Optional[str]
    subtitle: Optional[str]
    description: Optional[str]
    """Plain text; publisher HTML is removed.
    """
    language: Optional[str]
    """Primary BCP-47 language subtag.
    """
    explicit: Optional[bool]
    type: Optional[PodcastType]
    is_complete: bool
    """True when the feed declares that no more episodes will be published.
    """
    website_url: Optional[str]
    author_name: Optional[str]
    owner_name: Optional[str]
    owner_email: Optional[str]
    """Contact email the publisher declares in the feed (itunes:owner). Paid plans only; null on
    Free. Shared hosting placeholder addresses are null on every plan.
    """
    copyright: Optional[str]
    artwork: Optional[PodcastArtwork]
    identifiers: PodcastIdentifiers
    provenance: PodcastProvenance
    """Whether this is the publisher's own podcast. `real`: the publisher's podcast, or no evidence
    otherwise. `copy`: the same title and episodes as an earlier, better established podcast,
    such as a re-upload by someone else or a feed the publisher replaced; `duplicate_of` names
    that podcast. `junk`: no playable audio, or placeholder episode titles. Copies and junk are
    left out of search and /v1/episodes; this object and its episode list still work.
    """
    duplicate_of: Optional[str]
    """Set when `provenance` is `copy`: the id of the podcast this one copies.
    """
    categories: List[CategorySummary]
    people: List[PodcastPerson]
    """People the publisher declares with Podcasting 2.0 <podcast:person> tags. Empty when the feed
    declares none, which is common for large commercial shows; hosts are not inferred from
    descriptions.
    """
    funding: List[PodcastFundingItem]
    feeds: List[Feed]
    """Every RSS feed resolved to this podcast, primary first, including feeds of podcasts merged
    into it.
    """
    episode_stats: PodcastEpisodeStats
    """Counted the same way as the episode list. Podcast responses are cached for up to 5 minutes,
    so right after an episode becomes visible the list can be ahead.
    """
    highlight: PodcastSearchResultHighlight


class PodcastSearchResultHighlight(TypedDict):
    title: Optional[str]
    """HTML-escaped text with matched words wrapped in <em>; safe to insert as HTML. Null when this
    field did not match.
    """
    author: Optional[str]
    """HTML-escaped text with matched words wrapped in <em>; safe to insert as HTML. Null when this
    field did not match.
    """


class SearchMeta(TypedDict):
    matched: SearchMetaMatched
    """all_words: every word matched. most_words: nothing matched every word, so about 60% of them
    had to match. corrected: podcast names after spelling correction.
    """
    total_estimate: int
    """Matching results, capped at 1,000 (the maximum depth).
    """
    has_more: bool
    next_cursor: Optional[str]


class ListLatestEpisodesResponse(TypedDict):
    data: List[EpisodeSummary]
    meta: PageMeta


class EpisodeSummary(TypedDict):
    id: str
    object: Literal["episode"]
    podcast_id: str
    podcast: PodcastSummary
    guid: str
    """The publisher's RSS GUID for the episode. When the feed gives the episode none, its audio
    URL, as Apple Podcasts uses.
    """
    title: Optional[str]
    subtitle: Optional[str]
    description: Optional[str]
    """Full description as plain text; publisher HTML is removed.
    """
    published_at: Optional[str]
    duration_seconds: Optional[int]
    explicit: Optional[bool]
    type: Optional[EpisodeType]
    """itunes:episodeType; `full` when the feed omits it, null for values outside the spec.
    """
    season_number: Optional[int]
    episode_number: Optional[int]
    website_url: Optional[str]
    artwork_url: Optional[str]
    """Episode artwork; null when the episode has none of its own.
    """
    media: Optional[EpisodeMedia]


class PageMeta(TypedDict):
    has_more: bool
    next_cursor: Optional[str]
    """Pass as `cursor` to fetch the next page; null on the last page.
    """


class Category(TypedDict):
    slug: str
    name: str
    parent_slug: Optional[str]
    object: Literal["category"]


class BatchPodcastsResponse(TypedDict):
    data: List[PodcastBatchItem]
    """One item per requested identifier, in request order.
    """
    meta: BatchPodcastsResponseMeta


class PodcastBatchItem(TypedDict):
    requested: str
    """The identifier as sent.
    """
    status: PodcastBatchItemStatus
    """found: `podcast` is set (the canonical podcast if the id was merged). ambiguous: several
    podcasts share the GUID; `candidates` lists them.
    """
    podcast: Optional[Podcast]
    candidates: List[PodcastCandidate]
    """Podcasts sharing an ambiguous GUID (at most 20); empty otherwise.
    """


class PodcastCandidate(TypedDict):
    """One of several podcasts sharing a GUID, with enough to choose between them.
    """
    id: str
    title: Optional[str]
    feed_url: Optional[str]
    """The podcast's primary feed URL.
    """
    episode_count: int
    latest_published_at: Optional[str]


class BatchPodcastsResponseMeta(TypedDict):
    found: int
    not_found: int
    ambiguous: int


class BatchEpisodesResponse(TypedDict):
    data: List[EpisodeBatchItem]
    """One item per requested id, in request order.
    """
    meta: BatchEpisodesResponseMeta


class EpisodeBatchItem(TypedDict):
    requested: str
    """The id as sent.
    """
    status: EpisodeBatchItemStatus
    """found: `episode` is set (the canonical episode if the id was merged).
    """
    episode: Optional[Episode]


class BatchEpisodesResponseMeta(TypedDict):
    found: int
    not_found: int


class ListPodcastEpisodesResponse(TypedDict):
    data: List[EpisodeSummary]
    meta: PageMeta


class Transcript(TypedDict):
    id: str
    language: str
    kind: TranscriptSummaryKind
    status: TranscriptSummaryStatus
    """available: parsed text can be fetched from the transcript endpoint. pending: not fetched or
    parsed yet, or being retried. unavailable: unsupported format or blocked.
    """
    sources: List[TranscriptSummarySourcesItem]
    """Every transcript URL the publisher declared for this transcript, across its feeds, without
    duplicates and sorted by URL. Declared links are not re-validated and may no longer resolve.
    """
    object: Literal["transcript"]
    episode_id: str
    source: Literal["publisher"]
    segments: Optional[List[TranscriptSegment]]
    """Parsed text. Returned only with `include=segments`, when status is available; null
    otherwise.
    """


class TranscriptSegment(TypedDict):
    start_seconds: Optional[float]
    end_seconds: Optional[float]
    speaker: Optional[str]
    text: str


SearchResult = Union[EpisodeSearchResult, PodcastSearchResult]


__all__ = [
    "BatchEpisodesResponse",
    "BatchEpisodesResponseMeta",
    "BatchPodcastsResponse",
    "BatchPodcastsResponseMeta",
    "Category",
    "CategorySummary",
    "Episode",
    "EpisodeAlternateMediaItem",
    "EpisodeBatchItem",
    "EpisodeBatchItemStatus",
    "EpisodeChapters",
    "EpisodeMedia",
    "EpisodeSearchResult",
    "EpisodeSearchResultHighlight",
    "EpisodeSummary",
    "EpisodeType",
    "Feed",
    "FeedStatus",
    "ListLatestEpisodesResponse",
    "ListPodcastEpisodesResponse",
    "ListPodcastEpisodesSort",
    "LookupEpisodeResponse",
    "LookupEpisodeResponseMeta",
    "LookupMatch",
    "LookupPodcastResponse",
    "LookupPodcastResponseMeta",
    "PageMeta",
    "Podcast",
    "PodcastArtwork",
    "PodcastBatchItem",
    "PodcastBatchItemStatus",
    "PodcastCandidate",
    "PodcastEpisodeStats",
    "PodcastFundingItem",
    "PodcastIdentifiers",
    "PodcastPerson",
    "PodcastProvenance",
    "PodcastSearchResult",
    "PodcastSearchResultHighlight",
    "PodcastSummary",
    "PodcastType",
    "SearchMeta",
    "SearchMetaMatched",
    "SearchResponse",
    "SearchResult",
    "SearchSort",
    "SearchType",
    "Transcript",
    "TranscriptSegment",
    "TranscriptSummary",
    "TranscriptSummaryKind",
    "TranscriptSummarySourcesItem",
    "TranscriptSummaryStatus",
]
