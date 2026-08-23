from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class EqualizerPresets(Base):
    __tablename__ = "equalizer_presets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    preset_name = Column(String, nullable=True)
    band_values = Column(String, nullable=True)
    bass_boost_enabled = Column(Integer, nullable=True)
    surround_enabled = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LibraryScanSessions(Base):
    __tablename__ = "library_scan_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scanned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    total_files_found = Column(Integer, nullable=True)
    new_files_added = Column(Integer, nullable=True)
    directories_scanned = Column(String, nullable=True)
    scan_status = Column(String, nullable=True)
    user_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ListeningHistory(Base):
    __tablename__ = "listening_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    track_id = Column(Integer, nullable=True)
    played_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completion_percentage = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MusicAlbums(Base):
    __tablename__ = "music_albums"

    id = Column(Integer, primary_key=True, autoincrement=True)
    album_title = Column(String)
    album_artist_name = Column(String, nullable=True)
    album_artwork_url = Column(String, nullable=True)
    release_year = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MusicArtists(Base):
    __tablename__ = "music_artists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    artist_name = Column(String)
    artist_image_url = Column(String, nullable=True)
    artist_bio = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MusicGenres(Base):
    __tablename__ = "music_genres"

    id = Column(Integer, primary_key=True, autoincrement=True)
    genre_name = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MusicPlaylists(Base):
    __tablename__ = "music_playlists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    playlist_name = Column(String)
    playlist_description = Column(String, nullable=True)
    playlist_cover_art_url = Column(String, nullable=True)
    playlist_is_auto_generated = Column(Integer, nullable=True)
    user_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MusicTracks(Base):
    __tablename__ = "music_tracks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    track_title = Column(String)
    track_artist_name = Column(String, nullable=True)
    track_album_name = Column(String, nullable=True)
    track_duration_seconds = Column(Integer, nullable=True)
    track_artwork_url = Column(String, nullable=True)
    track_genre = Column(String, nullable=True)
    track_year = Column(Integer, nullable=True)
    track_source = Column(String, nullable=True)
    track_local_file_path = Column(String, nullable=True)
    track_online_stream_url = Column(String, nullable=True)
    track_is_downloaded = Column(Integer, nullable=True)
    track_play_count = Column(Integer, nullable=True)
    track_is_liked = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OfflineDownloads(Base):
    __tablename__ = "offline_downloads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    track_id = Column(Integer, nullable=True)
    user_id = Column(Integer, nullable=True)
    downloaded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    file_size_bytes = Column(Integer, nullable=True)
    cache_path = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlaylistTrackEntries(Base):
    __tablename__ = "playlist_track_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    playlist_id = Column(Integer)
    track_id = Column(Integer)
    position = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SearchLogs(Base):
    __tablename__ = "search_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    query_text = Column(String, nullable=True)
    searched_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserAudioPreferences(Base):
    __tablename__ = "user_audio_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    equalizer_preset = Column(String, nullable=True)
    equalizer_bands = Column(String, nullable=True)
    streaming_quality = Column(String, nullable=True)
    crossfade_duration_ms = Column(Integer, nullable=True)
    theme = Column(String, nullable=True)
    bass_boost_enabled = Column(Integer, nullable=True)
    surround_enabled = Column(Integer, nullable=True)
    auto_play_enabled = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserLikedTracks(Base):
    __tablename__ = "user_liked_tracks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    track_id = Column(Integer, nullable=True)
    liked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


