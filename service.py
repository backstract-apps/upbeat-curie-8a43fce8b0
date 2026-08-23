from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def put_library_scan_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLibraryScanSessionsId,
):
    id: str = raw_data.id
    scanned_at_dt: str = convert_to_datetime(raw_data.scanned_at_dt)
    total_files_found: Union[int, float] = raw_data.total_files_found
    new_files_added: Union[int, float] = raw_data.new_files_added
    directories_scanned: str = raw_data.directories_scanned
    scan_status: str = raw_data.scan_status
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LibraryScanSessions)
    query = query.filter(and_(models.LibraryScanSessions.id == id))
    library_scan_sessions_edited_record = query.first()

    if library_scan_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "scan_status": scan_status,
            "created_at_dt": created_at_dt,
            "scanned_at_dt": scanned_at_dt,
            "new_files_added": new_files_added,
            "total_files_found": total_files_found,
            "directories_scanned": directories_scanned,
        }.items():
            setattr(library_scan_sessions_edited_record, key, value)

        db.commit()

        db.refresh(library_scan_sessions_edited_record)

        library_scan_sessions_edited_record = (
            library_scan_sessions_edited_record.to_dict()
            if hasattr(library_scan_sessions_edited_record, "to_dict")
            else vars(library_scan_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "library_scan_sessions_edited_record": library_scan_sessions_edited_record
        },
    }
    return res


async def get_search_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.SearchLogs)

    search_logs_all = query.all()
    search_logs_all = (
        [new_data.to_dict() for new_data in search_logs_all]
        if search_logs_all
        else search_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_logs_all": search_logs_all},
    }
    return res


async def get_music_artists(
    request: Request,
    db: Session,
):

    query = db.query(models.MusicArtists)

    music_artists_all = query.all()
    music_artists_all = (
        [new_data.to_dict() for new_data in music_artists_all]
        if music_artists_all
        else music_artists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_artists_all": music_artists_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_music_genres_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicGenres)
    query = query.filter(and_(models.MusicGenres.id == id))

    music_genres_one = query.first()

    music_genres_one = (
        (
            music_genres_one.to_dict()
            if hasattr(music_genres_one, "to_dict")
            else vars(music_genres_one)
        )
        if music_genres_one
        else music_genres_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_genres_one": music_genres_one},
    }
    return res


async def get_listening_history(
    request: Request,
    db: Session,
):

    query = db.query(models.ListeningHistory)

    listening_history_all = query.all()
    listening_history_all = (
        [new_data.to_dict() for new_data in listening_history_all]
        if listening_history_all
        else listening_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listening_history_all": listening_history_all},
    }
    return res


async def get_music_tracks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicTracks)
    query = query.filter(and_(models.MusicTracks.id == id))

    music_tracks_one = query.first()

    music_tracks_one = (
        (
            music_tracks_one.to_dict()
            if hasattr(music_tracks_one, "to_dict")
            else vars(music_tracks_one)
        )
        if music_tracks_one
        else music_tracks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_tracks_one": music_tracks_one},
    }
    return res


async def get_search_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SearchLogs)
    query = query.filter(and_(models.SearchLogs.id == id))

    search_logs_one = query.first()

    search_logs_one = (
        (
            search_logs_one.to_dict()
            if hasattr(search_logs_one, "to_dict")
            else vars(search_logs_one)
        )
        if search_logs_one
        else search_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_logs_one": search_logs_one},
    }
    return res


async def put_music_albums_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMusicAlbumsId,
):
    id: str = raw_data.id
    album_title: str = raw_data.album_title
    album_artist_name: str = raw_data.album_artist_name
    album_artwork_url: str = raw_data.album_artwork_url
    release_year: Union[int, float] = raw_data.release_year
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MusicAlbums)
    query = query.filter(and_(models.MusicAlbums.id == id))
    music_albums_edited_record = query.first()

    if music_albums_edited_record:
        for key, value in {
            "id": id,
            "album_title": album_title,
            "release_year": release_year,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "album_artist_name": album_artist_name,
            "album_artwork_url": album_artwork_url,
        }.items():
            setattr(music_albums_edited_record, key, value)

        db.commit()

        db.refresh(music_albums_edited_record)

        music_albums_edited_record = (
            music_albums_edited_record.to_dict()
            if hasattr(music_albums_edited_record, "to_dict")
            else vars(music_albums_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_albums_edited_record": music_albums_edited_record},
    }
    return res


async def get_offline_downloads(
    request: Request,
    db: Session,
):

    query = db.query(models.OfflineDownloads)

    offline_downloads_all = query.all()
    offline_downloads_all = (
        [new_data.to_dict() for new_data in offline_downloads_all]
        if offline_downloads_all
        else offline_downloads_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"offline_downloads_all": offline_downloads_all},
    }
    return res


async def get_playlist_track_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.PlaylistTrackEntries)

    playlist_track_entries_all = query.all()
    playlist_track_entries_all = (
        [new_data.to_dict() for new_data in playlist_track_entries_all]
        if playlist_track_entries_all
        else playlist_track_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_track_entries_all": playlist_track_entries_all},
    }
    return res


async def get_music_genres(
    request: Request,
    db: Session,
):

    query = db.query(models.MusicGenres)

    music_genres_all = query.all()
    music_genres_all = (
        [new_data.to_dict() for new_data in music_genres_all]
        if music_genres_all
        else music_genres_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_genres_all": music_genres_all},
    }
    return res


async def get_equalizer_presets(
    request: Request,
    db: Session,
):

    query = db.query(models.EqualizerPresets)

    equalizer_presets_all = query.all()
    equalizer_presets_all = (
        [new_data.to_dict() for new_data in equalizer_presets_all]
        if equalizer_presets_all
        else equalizer_presets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"equalizer_presets_all": equalizer_presets_all},
    }
    return res


async def get_user_liked_tracks(
    request: Request,
    db: Session,
):

    query = db.query(models.UserLikedTracks)

    user_liked_tracks_all = query.all()
    user_liked_tracks_all = (
        [new_data.to_dict() for new_data in user_liked_tracks_all]
        if user_liked_tracks_all
        else user_liked_tracks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_liked_tracks_all": user_liked_tracks_all},
    }
    return res


async def post_music_playlists(
    request: Request,
    db: Session,
    raw_data: schemas.PostMusicPlaylists,
):
    playlist_name: str = raw_data.playlist_name
    playlist_description: str = raw_data.playlist_description
    playlist_cover_art_url: str = raw_data.playlist_cover_art_url
    playlist_is_auto_generated: Union[int, float] = raw_data.playlist_is_auto_generated
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "playlist_name": playlist_name,
        "updated_at_dt": updated_at_dt,
        "playlist_description": playlist_description,
        "playlist_cover_art_url": playlist_cover_art_url,
        "playlist_is_auto_generated": playlist_is_auto_generated,
    }
    new_music_playlists = models.MusicPlaylists(**record_to_be_added)
    db.add(new_music_playlists)
    db.commit()
    db.refresh(new_music_playlists)
    music_playlists_inserted_record = new_music_playlists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_playlists_inserted_record": music_playlists_inserted_record},
    }
    return res


async def put_playlist_track_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlaylistTrackEntriesId,
):
    id: str = raw_data.id
    playlist_id: Union[int, float] = raw_data.playlist_id
    track_id: Union[int, float] = raw_data.track_id
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PlaylistTrackEntries)
    query = query.filter(and_(models.PlaylistTrackEntries.id == id))
    playlist_track_entries_edited_record = query.first()

    if playlist_track_entries_edited_record:
        for key, value in {
            "id": id,
            "position": position,
            "track_id": track_id,
            "playlist_id": playlist_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(playlist_track_entries_edited_record, key, value)

        db.commit()

        db.refresh(playlist_track_entries_edited_record)

        playlist_track_entries_edited_record = (
            playlist_track_entries_edited_record.to_dict()
            if hasattr(playlist_track_entries_edited_record, "to_dict")
            else vars(playlist_track_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "playlist_track_entries_edited_record": playlist_track_entries_edited_record
        },
    }
    return res


async def post_library_scan_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostLibraryScanSessions,
):
    scanned_at_dt: str = convert_to_datetime(raw_data.scanned_at_dt)
    total_files_found: Union[int, float] = raw_data.total_files_found
    new_files_added: Union[int, float] = raw_data.new_files_added
    directories_scanned: str = raw_data.directories_scanned
    scan_status: str = raw_data.scan_status
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "scan_status": scan_status,
        "created_at_dt": created_at_dt,
        "scanned_at_dt": scanned_at_dt,
        "new_files_added": new_files_added,
        "total_files_found": total_files_found,
        "directories_scanned": directories_scanned,
    }
    new_library_scan_sessions = models.LibraryScanSessions(**record_to_be_added)
    db.add(new_library_scan_sessions)
    db.commit()
    db.refresh(new_library_scan_sessions)
    library_scan_sessions_inserted_record = new_library_scan_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "library_scan_sessions_inserted_record": library_scan_sessions_inserted_record
        },
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_user_audio_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.UserAudioPreferences)

    user_audio_preferences_all = query.all()
    user_audio_preferences_all = (
        [new_data.to_dict() for new_data in user_audio_preferences_all]
        if user_audio_preferences_all
        else user_audio_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_audio_preferences_all": user_audio_preferences_all},
    }
    return res


async def get_music_tracks(
    request: Request,
    db: Session,
):

    query = db.query(models.MusicTracks)

    music_tracks_all = query.all()
    music_tracks_all = (
        [new_data.to_dict() for new_data in music_tracks_all]
        if music_tracks_all
        else music_tracks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_tracks_all": music_tracks_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """n67fYxLGsfp0FG1XT26GOgp5_chgwQRUJ7heWO9i0Fg="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_music_albums(
    request: Request,
    db: Session,
):

    query = db.query(models.MusicAlbums)

    music_albums_all = query.all()
    music_albums_all = (
        [new_data.to_dict() for new_data in music_albums_all]
        if music_albums_all
        else music_albums_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_albums_all": music_albums_all},
    }
    return res


async def get_music_albums_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicAlbums)
    query = query.filter(and_(models.MusicAlbums.id == id))

    music_albums_one = query.first()

    music_albums_one = (
        (
            music_albums_one.to_dict()
            if hasattr(music_albums_one, "to_dict")
            else vars(music_albums_one)
        )
        if music_albums_one
        else music_albums_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_albums_one": music_albums_one},
    }
    return res


async def post_music_albums(
    request: Request,
    db: Session,
    raw_data: schemas.PostMusicAlbums,
):
    album_title: str = raw_data.album_title
    album_artist_name: str = raw_data.album_artist_name
    album_artwork_url: str = raw_data.album_artwork_url
    release_year: Union[int, float] = raw_data.release_year
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "album_title": album_title,
        "release_year": release_year,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "album_artist_name": album_artist_name,
        "album_artwork_url": album_artwork_url,
    }
    new_music_albums = models.MusicAlbums(**record_to_be_added)
    db.add(new_music_albums)
    db.commit()
    db.refresh(new_music_albums)
    music_albums_inserted_record = new_music_albums.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_albums_inserted_record": music_albums_inserted_record},
    }
    return res


async def get_library_scan_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.LibraryScanSessions)

    library_scan_sessions_all = query.all()
    library_scan_sessions_all = (
        [new_data.to_dict() for new_data in library_scan_sessions_all]
        if library_scan_sessions_all
        else library_scan_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"library_scan_sessions_all": library_scan_sessions_all},
    }
    return res


async def get_library_scan_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LibraryScanSessions)
    query = query.filter(and_(models.LibraryScanSessions.id == id))

    library_scan_sessions_one = query.first()

    library_scan_sessions_one = (
        (
            library_scan_sessions_one.to_dict()
            if hasattr(library_scan_sessions_one, "to_dict")
            else vars(library_scan_sessions_one)
        )
        if library_scan_sessions_one
        else library_scan_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"library_scan_sessions_one": library_scan_sessions_one},
    }
    return res


async def get_playlist_track_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlaylistTrackEntries)
    query = query.filter(and_(models.PlaylistTrackEntries.id == id))

    playlist_track_entries_one = query.first()

    playlist_track_entries_one = (
        (
            playlist_track_entries_one.to_dict()
            if hasattr(playlist_track_entries_one, "to_dict")
            else vars(playlist_track_entries_one)
        )
        if playlist_track_entries_one
        else playlist_track_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_track_entries_one": playlist_track_entries_one},
    }
    return res


async def get_music_playlists(
    request: Request,
    db: Session,
):

    query = db.query(models.MusicPlaylists)

    music_playlists_all = query.all()
    music_playlists_all = (
        [new_data.to_dict() for new_data in music_playlists_all]
        if music_playlists_all
        else music_playlists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_playlists_all": music_playlists_all},
    }
    return res


async def get_music_playlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicPlaylists)
    query = query.filter(and_(models.MusicPlaylists.id == id))

    music_playlists_one = query.first()

    music_playlists_one = (
        (
            music_playlists_one.to_dict()
            if hasattr(music_playlists_one, "to_dict")
            else vars(music_playlists_one)
        )
        if music_playlists_one
        else music_playlists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_playlists_one": music_playlists_one},
    }
    return res


async def post_playlist_track_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlaylistTrackEntries,
):
    playlist_id: Union[int, float] = raw_data.playlist_id
    track_id: Union[int, float] = raw_data.track_id
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "position": position,
        "track_id": track_id,
        "playlist_id": playlist_id,
        "created_at_dt": created_at_dt,
    }
    new_playlist_track_entries = models.PlaylistTrackEntries(**record_to_be_added)
    db.add(new_playlist_track_entries)
    db.commit()
    db.refresh(new_playlist_track_entries)
    playlist_track_entries_inserted_record = new_playlist_track_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "playlist_track_entries_inserted_record": playlist_track_entries_inserted_record
        },
    }
    return res


async def get_user_liked_tracks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserLikedTracks)
    query = query.filter(and_(models.UserLikedTracks.id == id))

    user_liked_tracks_one = query.first()

    user_liked_tracks_one = (
        (
            user_liked_tracks_one.to_dict()
            if hasattr(user_liked_tracks_one, "to_dict")
            else vars(user_liked_tracks_one)
        )
        if user_liked_tracks_one
        else user_liked_tracks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_liked_tracks_one": user_liked_tracks_one},
    }
    return res


async def post_user_liked_tracks(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserLikedTracks,
):
    user_id: Union[int, float] = raw_data.user_id
    track_id: Union[int, float] = raw_data.track_id
    liked_at_dt: str = convert_to_datetime(raw_data.liked_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "track_id": track_id,
        "liked_at_dt": liked_at_dt,
        "created_at_dt": created_at_dt,
    }
    new_user_liked_tracks = models.UserLikedTracks(**record_to_be_added)
    db.add(new_user_liked_tracks)
    db.commit()
    db.refresh(new_user_liked_tracks)
    user_liked_tracks_inserted_record = new_user_liked_tracks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_liked_tracks_inserted_record": user_liked_tracks_inserted_record
        },
    }
    return res


async def put_user_liked_tracks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserLikedTracksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    track_id: Union[int, float] = raw_data.track_id
    liked_at_dt: str = convert_to_datetime(raw_data.liked_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserLikedTracks)
    query = query.filter(and_(models.UserLikedTracks.id == id))
    user_liked_tracks_edited_record = query.first()

    if user_liked_tracks_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "track_id": track_id,
            "liked_at_dt": liked_at_dt,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_liked_tracks_edited_record, key, value)

        db.commit()

        db.refresh(user_liked_tracks_edited_record)

        user_liked_tracks_edited_record = (
            user_liked_tracks_edited_record.to_dict()
            if hasattr(user_liked_tracks_edited_record, "to_dict")
            else vars(user_liked_tracks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_liked_tracks_edited_record": user_liked_tracks_edited_record},
    }
    return res


async def delete_user_liked_tracks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserLikedTracks)
    query = query.filter(and_(models.UserLikedTracks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_liked_tracks_deleted = record_to_delete.to_dict()
    else:
        user_liked_tracks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_liked_tracks_deleted": user_liked_tracks_deleted},
    }
    return res


async def get_equalizer_presets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EqualizerPresets)
    query = query.filter(and_(models.EqualizerPresets.id == id))

    equalizer_presets_one = query.first()

    equalizer_presets_one = (
        (
            equalizer_presets_one.to_dict()
            if hasattr(equalizer_presets_one, "to_dict")
            else vars(equalizer_presets_one)
        )
        if equalizer_presets_one
        else equalizer_presets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"equalizer_presets_one": equalizer_presets_one},
    }
    return res


async def post_equalizer_presets(
    request: Request,
    db: Session,
    raw_data: schemas.PostEqualizerPresets,
):
    user_id: Union[int, float] = raw_data.user_id
    preset_name: str = raw_data.preset_name
    band_values: str = raw_data.band_values
    bass_boost_enabled: Union[int, float] = raw_data.bass_boost_enabled
    surround_enabled: Union[int, float] = raw_data.surround_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "band_values": band_values,
        "preset_name": preset_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "surround_enabled": surround_enabled,
        "bass_boost_enabled": bass_boost_enabled,
    }
    new_equalizer_presets = models.EqualizerPresets(**record_to_be_added)
    db.add(new_equalizer_presets)
    db.commit()
    db.refresh(new_equalizer_presets)
    equalizer_presets_inserted_record = new_equalizer_presets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "equalizer_presets_inserted_record": equalizer_presets_inserted_record
        },
    }
    return res


async def put_equalizer_presets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEqualizerPresetsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    preset_name: str = raw_data.preset_name
    band_values: str = raw_data.band_values
    bass_boost_enabled: Union[int, float] = raw_data.bass_boost_enabled
    surround_enabled: Union[int, float] = raw_data.surround_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.EqualizerPresets)
    query = query.filter(and_(models.EqualizerPresets.id == id))
    equalizer_presets_edited_record = query.first()

    if equalizer_presets_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "band_values": band_values,
            "preset_name": preset_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "surround_enabled": surround_enabled,
            "bass_boost_enabled": bass_boost_enabled,
        }.items():
            setattr(equalizer_presets_edited_record, key, value)

        db.commit()

        db.refresh(equalizer_presets_edited_record)

        equalizer_presets_edited_record = (
            equalizer_presets_edited_record.to_dict()
            if hasattr(equalizer_presets_edited_record, "to_dict")
            else vars(equalizer_presets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"equalizer_presets_edited_record": equalizer_presets_edited_record},
    }
    return res


async def delete_equalizer_presets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EqualizerPresets)
    query = query.filter(and_(models.EqualizerPresets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        equalizer_presets_deleted = record_to_delete.to_dict()
    else:
        equalizer_presets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"equalizer_presets_deleted": equalizer_presets_deleted},
    }
    return res


async def delete_playlist_track_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlaylistTrackEntries)
    query = query.filter(and_(models.PlaylistTrackEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        playlist_track_entries_deleted = record_to_delete.to_dict()
    else:
        playlist_track_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_track_entries_deleted": playlist_track_entries_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """n67fYxLGsfp0FG1XT26GOgp5_chgwQRUJ7heWO9i0Fg="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def put_music_playlists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMusicPlaylistsId,
):
    id: str = raw_data.id
    playlist_name: str = raw_data.playlist_name
    playlist_description: str = raw_data.playlist_description
    playlist_cover_art_url: str = raw_data.playlist_cover_art_url
    playlist_is_auto_generated: Union[int, float] = raw_data.playlist_is_auto_generated
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MusicPlaylists)
    query = query.filter(and_(models.MusicPlaylists.id == id))
    music_playlists_edited_record = query.first()

    if music_playlists_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "playlist_name": playlist_name,
            "updated_at_dt": updated_at_dt,
            "playlist_description": playlist_description,
            "playlist_cover_art_url": playlist_cover_art_url,
            "playlist_is_auto_generated": playlist_is_auto_generated,
        }.items():
            setattr(music_playlists_edited_record, key, value)

        db.commit()

        db.refresh(music_playlists_edited_record)

        music_playlists_edited_record = (
            music_playlists_edited_record.to_dict()
            if hasattr(music_playlists_edited_record, "to_dict")
            else vars(music_playlists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_playlists_edited_record": music_playlists_edited_record},
    }
    return res


async def delete_music_playlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicPlaylists)
    query = query.filter(and_(models.MusicPlaylists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        music_playlists_deleted = record_to_delete.to_dict()
    else:
        music_playlists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_playlists_deleted": music_playlists_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtb2hpdGt1bWF3YXQxNjA0QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImMyOTc5YTIzMGZlNjQ2ZjBiOGY0YmEyODFiYzVmMjBkIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIm1vaGl0a3VtYXdhdDE2MDQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODgxMDI4ODgsICJleHBpcnlfdGltZSI6IDE3ODgxMDI4ODh9UsU9VL0k3G2AF2bAUDkOGySW6F4vUfBiuMK4PZ1tshpZOQY9LgBToqp8tA4s4ecDuWxzUcFgULbKm-AkBrn0Ag",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_fe796b0d54994bb19647c766d3395e22",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """n67fYxLGsfp0FG1XT26GOgp5_chgwQRUJ7heWO9i0Fg=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def delete_library_scan_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LibraryScanSessions)
    query = query.filter(and_(models.LibraryScanSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        library_scan_sessions_deleted = record_to_delete.to_dict()
    else:
        library_scan_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"library_scan_sessions_deleted": library_scan_sessions_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_music_artists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicArtists)
    query = query.filter(and_(models.MusicArtists.id == id))

    music_artists_one = query.first()

    music_artists_one = (
        (
            music_artists_one.to_dict()
            if hasattr(music_artists_one, "to_dict")
            else vars(music_artists_one)
        )
        if music_artists_one
        else music_artists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_artists_one": music_artists_one},
    }
    return res


async def post_music_artists(
    request: Request,
    db: Session,
    raw_data: schemas.PostMusicArtists,
):
    artist_name: str = raw_data.artist_name
    artist_image_url: str = raw_data.artist_image_url
    artist_bio: str = raw_data.artist_bio
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "artist_bio": artist_bio,
        "artist_name": artist_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "artist_image_url": artist_image_url,
    }
    new_music_artists = models.MusicArtists(**record_to_be_added)
    db.add(new_music_artists)
    db.commit()
    db.refresh(new_music_artists)
    music_artists_inserted_record = new_music_artists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_artists_inserted_record": music_artists_inserted_record},
    }
    return res


async def put_music_artists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMusicArtistsId,
):
    id: str = raw_data.id
    artist_name: str = raw_data.artist_name
    artist_image_url: str = raw_data.artist_image_url
    artist_bio: str = raw_data.artist_bio
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MusicArtists)
    query = query.filter(and_(models.MusicArtists.id == id))
    music_artists_edited_record = query.first()

    if music_artists_edited_record:
        for key, value in {
            "id": id,
            "artist_bio": artist_bio,
            "artist_name": artist_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "artist_image_url": artist_image_url,
        }.items():
            setattr(music_artists_edited_record, key, value)

        db.commit()

        db.refresh(music_artists_edited_record)

        music_artists_edited_record = (
            music_artists_edited_record.to_dict()
            if hasattr(music_artists_edited_record, "to_dict")
            else vars(music_artists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_artists_edited_record": music_artists_edited_record},
    }
    return res


async def delete_music_artists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicArtists)
    query = query.filter(and_(models.MusicArtists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        music_artists_deleted = record_to_delete.to_dict()
    else:
        music_artists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_artists_deleted": music_artists_deleted},
    }
    return res


async def get_user_audio_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAudioPreferences)
    query = query.filter(and_(models.UserAudioPreferences.id == id))

    user_audio_preferences_one = query.first()

    user_audio_preferences_one = (
        (
            user_audio_preferences_one.to_dict()
            if hasattr(user_audio_preferences_one, "to_dict")
            else vars(user_audio_preferences_one)
        )
        if user_audio_preferences_one
        else user_audio_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_audio_preferences_one": user_audio_preferences_one},
    }
    return res


async def post_user_audio_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserAudioPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    equalizer_preset: str = raw_data.equalizer_preset
    equalizer_bands: str = raw_data.equalizer_bands
    streaming_quality: str = raw_data.streaming_quality
    crossfade_duration_ms: Union[int, float] = raw_data.crossfade_duration_ms
    theme: str = raw_data.theme
    bass_boost_enabled: Union[int, float] = raw_data.bass_boost_enabled
    surround_enabled: Union[int, float] = raw_data.surround_enabled
    auto_play_enabled: Union[int, float] = raw_data.auto_play_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "theme": theme,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "equalizer_bands": equalizer_bands,
        "equalizer_preset": equalizer_preset,
        "surround_enabled": surround_enabled,
        "auto_play_enabled": auto_play_enabled,
        "streaming_quality": streaming_quality,
        "bass_boost_enabled": bass_boost_enabled,
        "crossfade_duration_ms": crossfade_duration_ms,
    }
    new_user_audio_preferences = models.UserAudioPreferences(**record_to_be_added)
    db.add(new_user_audio_preferences)
    db.commit()
    db.refresh(new_user_audio_preferences)
    user_audio_preferences_inserted_record = new_user_audio_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_audio_preferences_inserted_record": user_audio_preferences_inserted_record
        },
    }
    return res


async def put_user_audio_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserAudioPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    equalizer_preset: str = raw_data.equalizer_preset
    equalizer_bands: str = raw_data.equalizer_bands
    streaming_quality: str = raw_data.streaming_quality
    crossfade_duration_ms: Union[int, float] = raw_data.crossfade_duration_ms
    theme: str = raw_data.theme
    bass_boost_enabled: Union[int, float] = raw_data.bass_boost_enabled
    surround_enabled: Union[int, float] = raw_data.surround_enabled
    auto_play_enabled: Union[int, float] = raw_data.auto_play_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserAudioPreferences)
    query = query.filter(and_(models.UserAudioPreferences.id == id))
    user_audio_preferences_edited_record = query.first()

    if user_audio_preferences_edited_record:
        for key, value in {
            "id": id,
            "theme": theme,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "equalizer_bands": equalizer_bands,
            "equalizer_preset": equalizer_preset,
            "surround_enabled": surround_enabled,
            "auto_play_enabled": auto_play_enabled,
            "streaming_quality": streaming_quality,
            "bass_boost_enabled": bass_boost_enabled,
            "crossfade_duration_ms": crossfade_duration_ms,
        }.items():
            setattr(user_audio_preferences_edited_record, key, value)

        db.commit()

        db.refresh(user_audio_preferences_edited_record)

        user_audio_preferences_edited_record = (
            user_audio_preferences_edited_record.to_dict()
            if hasattr(user_audio_preferences_edited_record, "to_dict")
            else vars(user_audio_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_audio_preferences_edited_record": user_audio_preferences_edited_record
        },
    }
    return res


async def delete_user_audio_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAudioPreferences)
    query = query.filter(and_(models.UserAudioPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_audio_preferences_deleted = record_to_delete.to_dict()
    else:
        user_audio_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_audio_preferences_deleted": user_audio_preferences_deleted},
    }
    return res


async def get_listening_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ListeningHistory)
    query = query.filter(and_(models.ListeningHistory.id == id))

    listening_history_one = query.first()

    listening_history_one = (
        (
            listening_history_one.to_dict()
            if hasattr(listening_history_one, "to_dict")
            else vars(listening_history_one)
        )
        if listening_history_one
        else listening_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listening_history_one": listening_history_one},
    }
    return res


async def post_listening_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostListeningHistory,
):
    user_id: Union[int, float] = raw_data.user_id
    track_id: Union[int, float] = raw_data.track_id
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)
    completion_percentage: Union[int, float] = raw_data.completion_percentage
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "track_id": track_id,
        "played_at_dt": played_at_dt,
        "created_at_dt": created_at_dt,
        "completion_percentage": completion_percentage,
    }
    new_listening_history = models.ListeningHistory(**record_to_be_added)
    db.add(new_listening_history)
    db.commit()
    db.refresh(new_listening_history)
    listening_history_inserted_record = new_listening_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "listening_history_inserted_record": listening_history_inserted_record
        },
    }
    return res


async def put_listening_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutListeningHistoryId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    track_id: Union[int, float] = raw_data.track_id
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)
    completion_percentage: Union[int, float] = raw_data.completion_percentage
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ListeningHistory)
    query = query.filter(and_(models.ListeningHistory.id == id))
    listening_history_edited_record = query.first()

    if listening_history_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "track_id": track_id,
            "played_at_dt": played_at_dt,
            "created_at_dt": created_at_dt,
            "completion_percentage": completion_percentage,
        }.items():
            setattr(listening_history_edited_record, key, value)

        db.commit()

        db.refresh(listening_history_edited_record)

        listening_history_edited_record = (
            listening_history_edited_record.to_dict()
            if hasattr(listening_history_edited_record, "to_dict")
            else vars(listening_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listening_history_edited_record": listening_history_edited_record},
    }
    return res


async def delete_listening_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ListeningHistory)
    query = query.filter(and_(models.ListeningHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        listening_history_deleted = record_to_delete.to_dict()
    else:
        listening_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listening_history_deleted": listening_history_deleted},
    }
    return res


async def post_music_genres(
    request: Request,
    db: Session,
    raw_data: schemas.PostMusicGenres,
):
    genre_name: str = raw_data.genre_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {"genre_name": genre_name, "created_at_dt": created_at_dt}
    new_music_genres = models.MusicGenres(**record_to_be_added)
    db.add(new_music_genres)
    db.commit()
    db.refresh(new_music_genres)
    music_genres_inserted_record = new_music_genres.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_genres_inserted_record": music_genres_inserted_record},
    }
    return res


async def put_music_genres_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMusicGenresId,
):
    id: str = raw_data.id
    genre_name: str = raw_data.genre_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MusicGenres)
    query = query.filter(and_(models.MusicGenres.id == id))
    music_genres_edited_record = query.first()

    if music_genres_edited_record:
        for key, value in {
            "id": id,
            "genre_name": genre_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(music_genres_edited_record, key, value)

        db.commit()

        db.refresh(music_genres_edited_record)

        music_genres_edited_record = (
            music_genres_edited_record.to_dict()
            if hasattr(music_genres_edited_record, "to_dict")
            else vars(music_genres_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_genres_edited_record": music_genres_edited_record},
    }
    return res


async def delete_music_genres_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicGenres)
    query = query.filter(and_(models.MusicGenres.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        music_genres_deleted = record_to_delete.to_dict()
    else:
        music_genres_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_genres_deleted": music_genres_deleted},
    }
    return res


async def post_music_tracks(
    request: Request,
    db: Session,
    raw_data: schemas.PostMusicTracks,
):
    track_title: str = raw_data.track_title
    track_artist_name: str = raw_data.track_artist_name
    track_album_name: str = raw_data.track_album_name
    track_duration_seconds: Union[int, float] = raw_data.track_duration_seconds
    track_artwork_url: str = raw_data.track_artwork_url
    track_genre: str = raw_data.track_genre
    track_year: Union[int, float] = raw_data.track_year
    track_source: str = raw_data.track_source
    track_local_file_path: str = raw_data.track_local_file_path
    track_online_stream_url: str = raw_data.track_online_stream_url
    track_is_downloaded: Union[int, float] = raw_data.track_is_downloaded
    track_play_count: Union[int, float] = raw_data.track_play_count
    track_is_liked: Union[int, float] = raw_data.track_is_liked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "track_year": track_year,
        "track_genre": track_genre,
        "track_title": track_title,
        "track_source": track_source,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "track_is_liked": track_is_liked,
        "track_album_name": track_album_name,
        "track_play_count": track_play_count,
        "track_artist_name": track_artist_name,
        "track_artwork_url": track_artwork_url,
        "track_is_downloaded": track_is_downloaded,
        "track_local_file_path": track_local_file_path,
        "track_duration_seconds": track_duration_seconds,
        "track_online_stream_url": track_online_stream_url,
    }
    new_music_tracks = models.MusicTracks(**record_to_be_added)
    db.add(new_music_tracks)
    db.commit()
    db.refresh(new_music_tracks)
    music_tracks_inserted_record = new_music_tracks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_tracks_inserted_record": music_tracks_inserted_record},
    }
    return res


async def put_music_tracks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMusicTracksId,
):
    id: str = raw_data.id
    track_title: str = raw_data.track_title
    track_artist_name: str = raw_data.track_artist_name
    track_album_name: str = raw_data.track_album_name
    track_duration_seconds: Union[int, float] = raw_data.track_duration_seconds
    track_artwork_url: str = raw_data.track_artwork_url
    track_genre: str = raw_data.track_genre
    track_year: Union[int, float] = raw_data.track_year
    track_source: str = raw_data.track_source
    track_local_file_path: str = raw_data.track_local_file_path
    track_online_stream_url: str = raw_data.track_online_stream_url
    track_is_downloaded: Union[int, float] = raw_data.track_is_downloaded
    track_play_count: Union[int, float] = raw_data.track_play_count
    track_is_liked: Union[int, float] = raw_data.track_is_liked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MusicTracks)
    query = query.filter(and_(models.MusicTracks.id == id))
    music_tracks_edited_record = query.first()

    if music_tracks_edited_record:
        for key, value in {
            "id": id,
            "track_year": track_year,
            "track_genre": track_genre,
            "track_title": track_title,
            "track_source": track_source,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "track_is_liked": track_is_liked,
            "track_album_name": track_album_name,
            "track_play_count": track_play_count,
            "track_artist_name": track_artist_name,
            "track_artwork_url": track_artwork_url,
            "track_is_downloaded": track_is_downloaded,
            "track_local_file_path": track_local_file_path,
            "track_duration_seconds": track_duration_seconds,
            "track_online_stream_url": track_online_stream_url,
        }.items():
            setattr(music_tracks_edited_record, key, value)

        db.commit()

        db.refresh(music_tracks_edited_record)

        music_tracks_edited_record = (
            music_tracks_edited_record.to_dict()
            if hasattr(music_tracks_edited_record, "to_dict")
            else vars(music_tracks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_tracks_edited_record": music_tracks_edited_record},
    }
    return res


async def delete_music_tracks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicTracks)
    query = query.filter(and_(models.MusicTracks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        music_tracks_deleted = record_to_delete.to_dict()
    else:
        music_tracks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_tracks_deleted": music_tracks_deleted},
    }
    return res


async def post_search_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostSearchLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    searched_at_dt: str = convert_to_datetime(raw_data.searched_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "query_text": query_text,
        "created_at_dt": created_at_dt,
        "searched_at_dt": searched_at_dt,
    }
    new_search_logs = models.SearchLogs(**record_to_be_added)
    db.add(new_search_logs)
    db.commit()
    db.refresh(new_search_logs)
    search_logs_inserted_record = new_search_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_logs_inserted_record": search_logs_inserted_record},
    }
    return res


async def put_search_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSearchLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    searched_at_dt: str = convert_to_datetime(raw_data.searched_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SearchLogs)
    query = query.filter(and_(models.SearchLogs.id == id))
    search_logs_edited_record = query.first()

    if search_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "query_text": query_text,
            "created_at_dt": created_at_dt,
            "searched_at_dt": searched_at_dt,
        }.items():
            setattr(search_logs_edited_record, key, value)

        db.commit()

        db.refresh(search_logs_edited_record)

        search_logs_edited_record = (
            search_logs_edited_record.to_dict()
            if hasattr(search_logs_edited_record, "to_dict")
            else vars(search_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_logs_edited_record": search_logs_edited_record},
    }
    return res


async def delete_search_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SearchLogs)
    query = query.filter(and_(models.SearchLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        search_logs_deleted = record_to_delete.to_dict()
    else:
        search_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_logs_deleted": search_logs_deleted},
    }
    return res


async def delete_music_albums_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicAlbums)
    query = query.filter(and_(models.MusicAlbums.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        music_albums_deleted = record_to_delete.to_dict()
    else:
        music_albums_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_albums_deleted": music_albums_deleted},
    }
    return res


async def get_offline_downloads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OfflineDownloads)
    query = query.filter(and_(models.OfflineDownloads.id == id))

    offline_downloads_one = query.first()

    offline_downloads_one = (
        (
            offline_downloads_one.to_dict()
            if hasattr(offline_downloads_one, "to_dict")
            else vars(offline_downloads_one)
        )
        if offline_downloads_one
        else offline_downloads_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"offline_downloads_one": offline_downloads_one},
    }
    return res


async def post_offline_downloads(
    request: Request,
    db: Session,
    raw_data: schemas.PostOfflineDownloads,
):
    track_id: Union[int, float] = raw_data.track_id
    user_id: Union[int, float] = raw_data.user_id
    downloaded_at_dt: str = convert_to_datetime(raw_data.downloaded_at_dt)
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    cache_path: str = raw_data.cache_path
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "track_id": track_id,
        "cache_path": cache_path,
        "created_at_dt": created_at_dt,
        "file_size_bytes": file_size_bytes,
        "downloaded_at_dt": downloaded_at_dt,
    }
    new_offline_downloads = models.OfflineDownloads(**record_to_be_added)
    db.add(new_offline_downloads)
    db.commit()
    db.refresh(new_offline_downloads)
    offline_downloads_inserted_record = new_offline_downloads.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "offline_downloads_inserted_record": offline_downloads_inserted_record
        },
    }
    return res


async def put_offline_downloads_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOfflineDownloadsId,
):
    id: str = raw_data.id
    track_id: Union[int, float] = raw_data.track_id
    user_id: Union[int, float] = raw_data.user_id
    downloaded_at_dt: str = convert_to_datetime(raw_data.downloaded_at_dt)
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    cache_path: str = raw_data.cache_path
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OfflineDownloads)
    query = query.filter(and_(models.OfflineDownloads.id == id))
    offline_downloads_edited_record = query.first()

    if offline_downloads_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "track_id": track_id,
            "cache_path": cache_path,
            "created_at_dt": created_at_dt,
            "file_size_bytes": file_size_bytes,
            "downloaded_at_dt": downloaded_at_dt,
        }.items():
            setattr(offline_downloads_edited_record, key, value)

        db.commit()

        db.refresh(offline_downloads_edited_record)

        offline_downloads_edited_record = (
            offline_downloads_edited_record.to_dict()
            if hasattr(offline_downloads_edited_record, "to_dict")
            else vars(offline_downloads_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"offline_downloads_edited_record": offline_downloads_edited_record},
    }
    return res


async def delete_offline_downloads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OfflineDownloads)
    query = query.filter(and_(models.OfflineDownloads.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        offline_downloads_deleted = record_to_delete.to_dict()
    else:
        offline_downloads_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"offline_downloads_deleted": offline_downloads_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
