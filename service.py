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

    secret_key = """YVdw6CxYkLhEcySMCcz_R9jOHCoL7O1Z7_D9I0olkE8="""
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


async def get_user_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.UserAchievements)

    user_achievements_all = query.all()
    user_achievements_all = (
        [new_data.to_dict() for new_data in user_achievements_all]
        if user_achievements_all
        else user_achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_all": user_achievements_all},
    }
    return res


async def get_user_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAchievements)
    query = query.filter(and_(models.UserAchievements.id == id))

    user_achievements_one = query.first()

    user_achievements_one = (
        (
            user_achievements_one.to_dict()
            if hasattr(user_achievements_one, "to_dict")
            else vars(user_achievements_one)
        )
        if user_achievements_one
        else user_achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_one": user_achievements_one},
    }
    return res


async def get_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.Achievements)

    achievements_all = query.all()
    achievements_all = (
        [new_data.to_dict() for new_data in achievements_all]
        if achievements_all
        else achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_all": achievements_all},
    }
    return res


async def get_game_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.GameSessions)

    game_sessions_all = query.all()
    game_sessions_all = (
        [new_data.to_dict() for new_data in game_sessions_all]
        if game_sessions_all
        else game_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_all": game_sessions_all},
    }
    return res


async def get_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    game_sessions_one = query.first()

    game_sessions_one = (
        (
            game_sessions_one.to_dict()
            if hasattr(game_sessions_one, "to_dict")
            else vars(game_sessions_one)
        )
        if game_sessions_one
        else game_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_one": game_sessions_one},
    }
    return res


async def post_game_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    category_slug: str = raw_data.category_slug
    is_daily_challenge: Union[int, float] = raw_data.is_daily_challenge
    score: Union[int, float] = raw_data.score
    xp_earned: Union[int, float] = raw_data.xp_earned
    coins_earned: Union[int, float] = raw_data.coins_earned
    accuracy: float = raw_data.accuracy
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    answers_snapshot: str = raw_data.answers_snapshot
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "score": score,
        "user_id": user_id,
        "accuracy": accuracy,
        "xp_earned": xp_earned,
        "coins_earned": coins_earned,
        "category_slug": category_slug,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
        "answers_snapshot": answers_snapshot,
        "duration_seconds": duration_seconds,
        "is_daily_challenge": is_daily_challenge,
    }
    new_game_sessions = models.GameSessions(**record_to_be_added)
    db.add(new_game_sessions)
    db.commit()
    db.refresh(new_game_sessions)
    game_sessions_inserted_record = new_game_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_inserted_record": game_sessions_inserted_record},
    }
    return res


async def get_refresh_tokens(
    request: Request,
    db: Session,
):

    query = db.query(models.RefreshTokens)

    refresh_tokens_all = query.all()
    refresh_tokens_all = (
        [new_data.to_dict() for new_data in refresh_tokens_all]
        if refresh_tokens_all
        else refresh_tokens_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"refresh_tokens_all": refresh_tokens_all},
    }
    return res


async def get_refresh_tokens_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RefreshTokens)
    query = query.filter(and_(models.RefreshTokens.id == id))

    refresh_tokens_one = query.first()

    refresh_tokens_one = (
        (
            refresh_tokens_one.to_dict()
            if hasattr(refresh_tokens_one, "to_dict")
            else vars(refresh_tokens_one)
        )
        if refresh_tokens_one
        else refresh_tokens_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"refresh_tokens_one": refresh_tokens_one},
    }
    return res


async def get_daily_challenges(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyChallenges)

    daily_challenges_all = query.all()
    daily_challenges_all = (
        [new_data.to_dict() for new_data in daily_challenges_all]
        if daily_challenges_all
        else daily_challenges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_all": daily_challenges_all},
    }
    return res


async def get_daily_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))

    daily_challenges_one = query.first()

    daily_challenges_one = (
        (
            daily_challenges_one.to_dict()
            if hasattr(daily_challenges_one, "to_dict")
            else vars(daily_challenges_one)
        )
        if daily_challenges_one
        else daily_challenges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_one": daily_challenges_one},
    }
    return res


async def post_daily_challenges(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyChallenges,
):
    challenge_date_dt: str = convert_to_datetime(raw_data.challenge_date_dt)
    questions_snapshot: str = raw_data.questions_snapshot
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "created_at_dt": created_at_dt,
        "challenge_date_dt": challenge_date_dt,
        "questions_snapshot": questions_snapshot,
    }
    new_daily_challenges = models.DailyChallenges(**record_to_be_added)
    db.add(new_daily_challenges)
    db.commit()
    db.refresh(new_daily_challenges)
    daily_challenges_inserted_record = new_daily_challenges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_inserted_record": daily_challenges_inserted_record},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ0YXdld2U0MzQ0QGtpbndzLmNvbSIsICJ1c2VyX2lkIjogImI5NDU0ZGFiNWM4MTQzNTA5ZjA5Y2YwNTk4MjQ3ZjE5IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogImI5NDU0ZGFiNWM4MTQzNTA5ZjA5Y2YwNTk4MjQ3ZjE5IiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgzOTI1ODIxLCAiZXhwaXJ5X3RpbWUiOiAxNzgzOTI1ODIxfYQDtxO19nsHLigYRZQZ3xgf-0kqyZOdZhig9vYK334tzaFY-ddd2a83YqOZ79z7ICHaXZw2EGUSNLQyjA7txAM",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_ec13a56d45494758b14f1c5ea071ebd0",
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


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    xp: Union[int, float] = raw_data.xp
    level: Union[int, float] = raw_data.level
    coins: Union[int, float] = raw_data.coins
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    last_active_date_dt: str = convert_to_datetime(raw_data.last_active_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "xp": xp,
        "coins": coins,
        "level": level,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "last_active_date_dt": last_active_date_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    xp: Union[int, float] = raw_data.xp
    level: Union[int, float] = raw_data.level
    coins: Union[int, float] = raw_data.coins
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    last_active_date_dt: str = convert_to_datetime(raw_data.last_active_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "xp": xp,
            "coins": coins,
            "level": level,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "last_active_date_dt": last_active_date_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def post_refresh_tokens(
    request: Request,
    db: Session,
    raw_data: schemas.PostRefreshTokens,
):
    user_id: Union[int, float] = raw_data.user_id
    token: str = raw_data.token
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "token": token,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_refresh_tokens = models.RefreshTokens(**record_to_be_added)
    db.add(new_refresh_tokens)
    db.commit()
    db.refresh(new_refresh_tokens)
    refresh_tokens_inserted_record = new_refresh_tokens.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"refresh_tokens_inserted_record": refresh_tokens_inserted_record},
    }
    return res


async def get_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.Questions)

    questions_all = query.all()
    questions_all = (
        [new_data.to_dict() for new_data in questions_all]
        if questions_all
        else questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_all": questions_all},
    }
    return res


async def get_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    questions_one = query.first()

    questions_one = (
        (
            questions_one.to_dict()
            if hasattr(questions_one, "to_dict")
            else vars(questions_one)
        )
        if questions_one
        else questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_one": questions_one},
    }
    return res


async def post_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuestions,
):
    category_slug: str = raw_data.category_slug
    difficulty: Union[int, float] = raw_data.difficulty
    question_text: str = raw_data.question_text
    options: str = raw_data.options
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "options": options,
        "difficulty": difficulty,
        "explanation": explanation,
        "category_slug": category_slug,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
        "correct_answer": correct_answer,
    }
    new_questions = models.Questions(**record_to_be_added)
    db.add(new_questions)
    db.commit()
    db.refresh(new_questions)
    questions_inserted_record = new_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_inserted_record": questions_inserted_record},
    }
    return res


async def put_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestionsId,
):
    id: str = raw_data.id
    category_slug: str = raw_data.category_slug
    difficulty: Union[int, float] = raw_data.difficulty
    question_text: str = raw_data.question_text
    options: str = raw_data.options
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))
    questions_edited_record = query.first()

    if questions_edited_record:
        for key, value in {
            "id": id,
            "options": options,
            "difficulty": difficulty,
            "explanation": explanation,
            "category_slug": category_slug,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
            "correct_answer": correct_answer,
        }.items():
            setattr(questions_edited_record, key, value)

        db.commit()

        db.refresh(questions_edited_record)

        questions_edited_record = (
            questions_edited_record.to_dict()
            if hasattr(questions_edited_record, "to_dict")
            else vars(questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_edited_record": questions_edited_record},
    }
    return res


async def delete_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        questions_deleted = record_to_delete.to_dict()
    else:
        questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_deleted": questions_deleted},
    }
    return res


async def put_daily_challenges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyChallengesId,
):
    id: str = raw_data.id
    challenge_date_dt: str = convert_to_datetime(raw_data.challenge_date_dt)
    questions_snapshot: str = raw_data.questions_snapshot
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))
    daily_challenges_edited_record = query.first()

    if daily_challenges_edited_record:
        for key, value in {
            "id": id,
            "created_at_dt": created_at_dt,
            "challenge_date_dt": challenge_date_dt,
            "questions_snapshot": questions_snapshot,
        }.items():
            setattr(daily_challenges_edited_record, key, value)

        db.commit()

        db.refresh(daily_challenges_edited_record)

        daily_challenges_edited_record = (
            daily_challenges_edited_record.to_dict()
            if hasattr(daily_challenges_edited_record, "to_dict")
            else vars(daily_challenges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_edited_record": daily_challenges_edited_record},
    }
    return res


async def delete_daily_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_challenges_deleted = record_to_delete.to_dict()
    else:
        daily_challenges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_deleted": daily_challenges_deleted},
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


async def get_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    achievements_one = query.first()

    achievements_one = (
        (
            achievements_one.to_dict()
            if hasattr(achievements_one, "to_dict")
            else vars(achievements_one)
        )
        if achievements_one
        else achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_one": achievements_one},
    }
    return res


async def post_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostAchievements,
):
    slug: str = raw_data.slug
    title: str = raw_data.title
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    criteria: str = raw_data.criteria
    xp_reward: Union[int, float] = raw_data.xp_reward
    coin_reward: Union[int, float] = raw_data.coin_reward
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "slug": slug,
        "title": title,
        "criteria": criteria,
        "icon_url": icon_url,
        "xp_reward": xp_reward,
        "coin_reward": coin_reward,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_achievements = models.Achievements(**record_to_be_added)
    db.add(new_achievements)
    db.commit()
    db.refresh(new_achievements)
    achievements_inserted_record = new_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_inserted_record": achievements_inserted_record},
    }
    return res


async def put_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAchievementsId,
):
    id: str = raw_data.id
    slug: str = raw_data.slug
    title: str = raw_data.title
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    criteria: str = raw_data.criteria
    xp_reward: Union[int, float] = raw_data.xp_reward
    coin_reward: Union[int, float] = raw_data.coin_reward
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))
    achievements_edited_record = query.first()

    if achievements_edited_record:
        for key, value in {
            "id": id,
            "slug": slug,
            "title": title,
            "criteria": criteria,
            "icon_url": icon_url,
            "xp_reward": xp_reward,
            "coin_reward": coin_reward,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(achievements_edited_record, key, value)

        db.commit()

        db.refresh(achievements_edited_record)

        achievements_edited_record = (
            achievements_edited_record.to_dict()
            if hasattr(achievements_edited_record, "to_dict")
            else vars(achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_edited_record": achievements_edited_record},
    }
    return res


async def delete_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        achievements_deleted = record_to_delete.to_dict()
    else:
        achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_deleted": achievements_deleted},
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

    secret_key = """YVdw6CxYkLhEcySMCcz_R9jOHCoL7O1Z7_D9I0olkE8="""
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


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def post_user_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserAchievements,
):
    user_id: Union[int, float] = raw_data.user_id
    achievement_id: Union[int, float] = raw_data.achievement_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "achievement_id": achievement_id,
        "unlocked_at_dt": unlocked_at_dt,
    }
    new_user_achievements = models.UserAchievements(**record_to_be_added)
    db.add(new_user_achievements)
    db.commit()
    db.refresh(new_user_achievements)
    user_achievements_inserted_record = new_user_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_achievements_inserted_record": user_achievements_inserted_record
        },
    }
    return res


async def put_user_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserAchievementsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    achievement_id: Union[int, float] = raw_data.achievement_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    query = db.query(models.UserAchievements)
    query = query.filter(and_(models.UserAchievements.id == id))
    user_achievements_edited_record = query.first()

    if user_achievements_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "achievement_id": achievement_id,
            "unlocked_at_dt": unlocked_at_dt,
        }.items():
            setattr(user_achievements_edited_record, key, value)

        db.commit()

        db.refresh(user_achievements_edited_record)

        user_achievements_edited_record = (
            user_achievements_edited_record.to_dict()
            if hasattr(user_achievements_edited_record, "to_dict")
            else vars(user_achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_edited_record": user_achievements_edited_record},
    }
    return res


async def delete_user_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAchievements)
    query = query.filter(and_(models.UserAchievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_achievements_deleted = record_to_delete.to_dict()
    else:
        user_achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_deleted": user_achievements_deleted},
    }
    return res


async def put_refresh_tokens_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRefreshTokensId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    token: str = raw_data.token
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RefreshTokens)
    query = query.filter(and_(models.RefreshTokens.id == id))
    refresh_tokens_edited_record = query.first()

    if refresh_tokens_edited_record:
        for key, value in {
            "id": id,
            "token": token,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(refresh_tokens_edited_record, key, value)

        db.commit()

        db.refresh(refresh_tokens_edited_record)

        refresh_tokens_edited_record = (
            refresh_tokens_edited_record.to_dict()
            if hasattr(refresh_tokens_edited_record, "to_dict")
            else vars(refresh_tokens_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"refresh_tokens_edited_record": refresh_tokens_edited_record},
    }
    return res


async def delete_refresh_tokens_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RefreshTokens)
    query = query.filter(and_(models.RefreshTokens.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        refresh_tokens_deleted = record_to_delete.to_dict()
    else:
        refresh_tokens_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"refresh_tokens_deleted": refresh_tokens_deleted},
    }
    return res


async def put_game_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_slug: str = raw_data.category_slug
    is_daily_challenge: Union[int, float] = raw_data.is_daily_challenge
    score: Union[int, float] = raw_data.score
    xp_earned: Union[int, float] = raw_data.xp_earned
    coins_earned: Union[int, float] = raw_data.coins_earned
    accuracy: float = raw_data.accuracy
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    answers_snapshot: str = raw_data.answers_snapshot
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))
    game_sessions_edited_record = query.first()

    if game_sessions_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "user_id": user_id,
            "accuracy": accuracy,
            "xp_earned": xp_earned,
            "coins_earned": coins_earned,
            "category_slug": category_slug,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
            "answers_snapshot": answers_snapshot,
            "duration_seconds": duration_seconds,
            "is_daily_challenge": is_daily_challenge,
        }.items():
            setattr(game_sessions_edited_record, key, value)

        db.commit()

        db.refresh(game_sessions_edited_record)

        game_sessions_edited_record = (
            game_sessions_edited_record.to_dict()
            if hasattr(game_sessions_edited_record, "to_dict")
            else vars(game_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_edited_record": game_sessions_edited_record},
    }
    return res


async def delete_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_sessions_deleted = record_to_delete.to_dict()
    else:
        game_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_deleted": game_sessions_deleted},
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
            """YVdw6CxYkLhEcySMCcz_R9jOHCoL7O1Z7_D9I0olkE8=""",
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
