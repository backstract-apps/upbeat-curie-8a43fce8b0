from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class EqualizerPresets(BaseModel):
    user_id: Optional[Union[int, float]]=None
    preset_name: Optional[str]=None
    band_values: Optional[str]=None
    bass_boost_enabled: Optional[Union[int, float]]=None
    surround_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEqualizerPresets(BaseModel):
    user_id: Optional[Union[int, float]]=None
    preset_name: Optional[str]=None
    band_values: Optional[str]=None
    bass_boost_enabled: Optional[Union[int, float]]=None
    surround_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LibraryScanSessions(BaseModel):
    scanned_at_dt: Optional[Any]=None
    total_files_found: Optional[Union[int, float]]=None
    new_files_added: Optional[Union[int, float]]=None
    directories_scanned: Optional[str]=None
    scan_status: Optional[str]=None
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadLibraryScanSessions(BaseModel):
    scanned_at_dt: Optional[Any]=None
    total_files_found: Optional[Union[int, float]]=None
    new_files_added: Optional[Union[int, float]]=None
    directories_scanned: Optional[str]=None
    scan_status: Optional[str]=None
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ListeningHistory(BaseModel):
    user_id: Optional[Union[int, float]]=None
    track_id: Optional[Union[int, float]]=None
    played_at_dt: Optional[Any]=None
    completion_percentage: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadListeningHistory(BaseModel):
    user_id: Optional[Union[int, float]]=None
    track_id: Optional[Union[int, float]]=None
    played_at_dt: Optional[Any]=None
    completion_percentage: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MusicAlbums(BaseModel):
    album_title: str
    album_artist_name: Optional[str]=None
    album_artwork_url: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMusicAlbums(BaseModel):
    album_title: str
    album_artist_name: Optional[str]=None
    album_artwork_url: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MusicArtists(BaseModel):
    artist_name: str
    artist_image_url: Optional[str]=None
    artist_bio: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMusicArtists(BaseModel):
    artist_name: str
    artist_image_url: Optional[str]=None
    artist_bio: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MusicGenres(BaseModel):
    genre_name: str
    created_at_dt: Optional[Any]=None


class ReadMusicGenres(BaseModel):
    genre_name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MusicPlaylists(BaseModel):
    playlist_name: str
    playlist_description: Optional[str]=None
    playlist_cover_art_url: Optional[str]=None
    playlist_is_auto_generated: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMusicPlaylists(BaseModel):
    playlist_name: str
    playlist_description: Optional[str]=None
    playlist_cover_art_url: Optional[str]=None
    playlist_is_auto_generated: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MusicTracks(BaseModel):
    track_title: str
    track_artist_name: Optional[str]=None
    track_album_name: Optional[str]=None
    track_duration_seconds: Optional[Union[int, float]]=None
    track_artwork_url: Optional[str]=None
    track_genre: Optional[str]=None
    track_year: Optional[Union[int, float]]=None
    track_source: Optional[str]=None
    track_local_file_path: Optional[str]=None
    track_online_stream_url: Optional[str]=None
    track_is_downloaded: Optional[Union[int, float]]=None
    track_play_count: Optional[Union[int, float]]=None
    track_is_liked: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMusicTracks(BaseModel):
    track_title: str
    track_artist_name: Optional[str]=None
    track_album_name: Optional[str]=None
    track_duration_seconds: Optional[Union[int, float]]=None
    track_artwork_url: Optional[str]=None
    track_genre: Optional[str]=None
    track_year: Optional[Union[int, float]]=None
    track_source: Optional[str]=None
    track_local_file_path: Optional[str]=None
    track_online_stream_url: Optional[str]=None
    track_is_downloaded: Optional[Union[int, float]]=None
    track_play_count: Optional[Union[int, float]]=None
    track_is_liked: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OfflineDownloads(BaseModel):
    track_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    downloaded_at_dt: Optional[Any]=None
    file_size_bytes: Optional[Union[int, float]]=None
    cache_path: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadOfflineDownloads(BaseModel):
    track_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    downloaded_at_dt: Optional[Any]=None
    file_size_bytes: Optional[Union[int, float]]=None
    cache_path: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlaylistTrackEntries(BaseModel):
    playlist_id: int
    track_id: int
    position: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPlaylistTrackEntries(BaseModel):
    playlist_id: int
    track_id: int
    position: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SearchLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    query_text: Optional[str]=None
    searched_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSearchLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    query_text: Optional[str]=None
    searched_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserAudioPreferences(BaseModel):
    user_id: Optional[Union[int, float]]=None
    equalizer_preset: Optional[str]=None
    equalizer_bands: Optional[str]=None
    streaming_quality: Optional[str]=None
    crossfade_duration_ms: Optional[Union[int, float]]=None
    theme: Optional[str]=None
    bass_boost_enabled: Optional[Union[int, float]]=None
    surround_enabled: Optional[Union[int, float]]=None
    auto_play_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserAudioPreferences(BaseModel):
    user_id: Optional[Union[int, float]]=None
    equalizer_preset: Optional[str]=None
    equalizer_bands: Optional[str]=None
    streaming_quality: Optional[str]=None
    crossfade_duration_ms: Optional[Union[int, float]]=None
    theme: Optional[str]=None
    bass_boost_enabled: Optional[Union[int, float]]=None
    surround_enabled: Optional[Union[int, float]]=None
    auto_play_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserLikedTracks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    track_id: Optional[Union[int, float]]=None
    liked_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadUserLikedTracks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    track_id: Optional[Union[int, float]]=None
    liked_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PutLibraryScanSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    scanned_at_dt: Optional[str]=None
    total_files_found: Optional[Union[int, float]]=None
    new_files_added: Optional[Union[int, float]]=None
    directories_scanned: Optional[str]=None
    scan_status: Optional[str]=None
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMusicAlbumsId(BaseModel):
    id: str = Field(..., max_length=100)
    album_title: str = Field(..., max_length=255)
    album_artist_name: Optional[str]=None
    album_artwork_url: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMusicPlaylists(BaseModel):
    playlist_name: str = Field(..., max_length=255)
    playlist_description: Optional[str]=None
    playlist_cover_art_url: Optional[str]=None
    playlist_is_auto_generated: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlaylistTrackEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    playlist_id: Union[int, float] = Field(...)
    track_id: Union[int, float] = Field(...)
    position: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLibraryScanSessions(BaseModel):
    scanned_at_dt: Optional[str]=None
    total_files_found: Optional[Union[int, float]]=None
    new_files_added: Optional[Union[int, float]]=None
    directories_scanned: Optional[str]=None
    scan_status: Optional[str]=None
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMusicAlbums(BaseModel):
    album_title: str = Field(..., max_length=255)
    album_artist_name: Optional[str]=None
    album_artwork_url: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlaylistTrackEntries(BaseModel):
    playlist_id: Union[int, float] = Field(...)
    track_id: Union[int, float] = Field(...)
    position: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserLikedTracks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    track_id: Optional[Union[int, float]]=None
    liked_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserLikedTracksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    track_id: Optional[Union[int, float]]=None
    liked_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEqualizerPresets(BaseModel):
    user_id: Optional[Union[int, float]]=None
    preset_name: Optional[str]=None
    band_values: Optional[str]=None
    bass_boost_enabled: Optional[Union[int, float]]=None
    surround_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEqualizerPresetsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    preset_name: Optional[str]=None
    band_values: Optional[str]=None
    bass_boost_enabled: Optional[Union[int, float]]=None
    surround_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutMusicPlaylistsId(BaseModel):
    id: str = Field(..., max_length=100)
    playlist_name: str = Field(..., max_length=255)
    playlist_description: Optional[str]=None
    playlist_cover_art_url: Optional[str]=None
    playlist_is_auto_generated: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMusicArtists(BaseModel):
    artist_name: str = Field(..., max_length=255)
    artist_image_url: Optional[str]=None
    artist_bio: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMusicArtistsId(BaseModel):
    id: str = Field(..., max_length=100)
    artist_name: str = Field(..., max_length=255)
    artist_image_url: Optional[str]=None
    artist_bio: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserAudioPreferences(BaseModel):
    user_id: Optional[int]=None
    equalizer_preset: Optional[str]=None
    equalizer_bands: Optional[str]=None
    streaming_quality: Optional[str]=None
    crossfade_duration_ms: Optional[int]=None
    theme: Optional[str]=None
    bass_boost_enabled: Optional[int]=None
    surround_enabled: Optional[int]=None
    auto_play_enabled: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserAudioPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    equalizer_preset: Optional[str]=None
    equalizer_bands: Optional[str]=None
    streaming_quality: Optional[str]=None
    crossfade_duration_ms: Optional[Union[int, float]]=None
    theme: Optional[str]=None
    bass_boost_enabled: Optional[Union[int, float]]=None
    surround_enabled: Optional[Union[int, float]]=None
    auto_play_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostListeningHistory(BaseModel):
    user_id: Optional[Union[int, float]]=None
    track_id: Optional[Union[int, float]]=None
    played_at_dt: Optional[str]=None
    completion_percentage: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutListeningHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    track_id: Optional[Union[int, float]]=None
    played_at_dt: Optional[str]=None
    completion_percentage: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMusicGenres(BaseModel):
    genre_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMusicGenresId(BaseModel):
    id: str = Field(..., max_length=100)
    genre_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMusicTracks(BaseModel):
    track_title: str = Field(..., max_length=255)
    track_artist_name: Optional[str]=None
    track_album_name: Optional[str]=None
    track_duration_seconds: Optional[Union[int, float]]=None
    track_artwork_url: Optional[str]=None
    track_genre: Optional[str]=None
    track_year: Optional[Union[int, float]]=None
    track_source: Optional[str]=None
    track_local_file_path: Optional[str]=None
    track_online_stream_url: Optional[str]=None
    track_is_downloaded: Optional[Union[int, float]]=None
    track_play_count: Optional[Union[int, float]]=None
    track_is_liked: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMusicTracksId(BaseModel):
    id: str = Field(..., max_length=100)
    track_title: str = Field(..., max_length=255)
    track_artist_name: Optional[str]=None
    track_album_name: Optional[str]=None
    track_duration_seconds: Optional[Union[int, float]]=None
    track_artwork_url: Optional[str]=None
    track_genre: Optional[str]=None
    track_year: Optional[Union[int, float]]=None
    track_source: Optional[str]=None
    track_local_file_path: Optional[str]=None
    track_online_stream_url: Optional[str]=None
    track_is_downloaded: Optional[Union[int, float]]=None
    track_play_count: Optional[Union[int, float]]=None
    track_is_liked: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSearchLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    query_text: Optional[str]=None
    searched_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSearchLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    query_text: Optional[str]=None
    searched_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOfflineDownloads(BaseModel):
    track_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    downloaded_at_dt: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    cache_path: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOfflineDownloadsId(BaseModel):
    id: str = Field(..., max_length=100)
    track_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    downloaded_at_dt: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    cache_path: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMusicGenresIdQueryParams(BaseModel):
    """Query parameter validation for get_music_genres_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMusicTracksIdQueryParams(BaseModel):
    """Query parameter validation for get_music_tracks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSearchLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_search_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMusicAlbumsIdQueryParams(BaseModel):
    """Query parameter validation for get_music_albums_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLibraryScanSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_library_scan_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlaylistTrackEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_playlist_track_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMusicPlaylistsIdQueryParams(BaseModel):
    """Query parameter validation for get_music_playlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserLikedTracksIdQueryParams(BaseModel):
    """Query parameter validation for get_user_liked_tracks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserLikedTracksIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_liked_tracks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEqualizerPresetsIdQueryParams(BaseModel):
    """Query parameter validation for get_equalizer_presets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEqualizerPresetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_equalizer_presets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlaylistTrackEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_playlist_track_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMusicPlaylistsIdQueryParams(BaseModel):
    """Query parameter validation for delete_music_playlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLibraryScanSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_library_scan_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMusicArtistsIdQueryParams(BaseModel):
    """Query parameter validation for get_music_artists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMusicArtistsIdQueryParams(BaseModel):
    """Query parameter validation for delete_music_artists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserAudioPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_audio_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserAudioPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_audio_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetListeningHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_listening_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteListeningHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_listening_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMusicGenresIdQueryParams(BaseModel):
    """Query parameter validation for delete_music_genres_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMusicTracksIdQueryParams(BaseModel):
    """Query parameter validation for delete_music_tracks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSearchLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_search_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMusicAlbumsIdQueryParams(BaseModel):
    """Query parameter validation for delete_music_albums_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOfflineDownloadsIdQueryParams(BaseModel):
    """Query parameter validation for get_offline_downloads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOfflineDownloadsIdQueryParams(BaseModel):
    """Query parameter validation for delete_offline_downloads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
