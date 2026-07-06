from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Achievements(BaseModel):
    slug: str
    title: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    criteria: Optional[str]=None
    xp_reward: Optional[Union[int, float]]=None
    coin_reward: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadAchievements(BaseModel):
    slug: str
    title: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    criteria: Optional[str]=None
    xp_reward: Optional[Union[int, float]]=None
    coin_reward: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DailyChallenges(BaseModel):
    challenge_date_dt: Any
    questions_snapshot: str
    created_at_dt: Optional[Any]=None


class ReadDailyChallenges(BaseModel):
    challenge_date_dt: Any
    questions_snapshot: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameSessions(BaseModel):
    user_id: int
    category_slug: str
    is_daily_challenge: Optional[Union[int, float]]=None
    score: Optional[Union[int, float]]=None
    xp_earned: Optional[Union[int, float]]=None
    coins_earned: Optional[Union[int, float]]=None
    accuracy: Optional[float]=None
    duration_seconds: Optional[Union[int, float]]=None
    answers_snapshot: Optional[str]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadGameSessions(BaseModel):
    user_id: int
    category_slug: str
    is_daily_challenge: Optional[Union[int, float]]=None
    score: Optional[Union[int, float]]=None
    xp_earned: Optional[Union[int, float]]=None
    coins_earned: Optional[Union[int, float]]=None
    accuracy: Optional[float]=None
    duration_seconds: Optional[Union[int, float]]=None
    answers_snapshot: Optional[str]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Questions(BaseModel):
    category_slug: str
    difficulty: int
    question_text: str
    options: str
    correct_answer: str
    explanation: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadQuestions(BaseModel):
    category_slug: str
    difficulty: int
    question_text: str
    options: str
    correct_answer: str
    explanation: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RefreshTokens(BaseModel):
    user_id: int
    token: str
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None


class ReadRefreshTokens(BaseModel):
    user_id: int
    token: str
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserAchievements(BaseModel):
    user_id: int
    achievement_id: int
    unlocked_at_dt: Optional[Any]=None


class ReadUserAchievements(BaseModel):
    user_id: int
    achievement_id: int
    unlocked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    xp: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    coins: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    xp: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    coins: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostGameSessions(BaseModel):
    user_id: int = Field(...)
    category_slug: str = Field(..., max_length=50)
    is_daily_challenge: Optional[int]=None
    score: Optional[int]=None
    xp_earned: Optional[int]=None
    coins_earned: Optional[int]=None
    accuracy: Optional[Any]=None
    duration_seconds: Optional[int]=None
    answers_snapshot: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyChallenges(BaseModel):
    challenge_date_dt: str = Field(..., max_length=100)
    questions_snapshot: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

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



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    xp: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    coins: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    xp: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    coins: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRefreshTokens(BaseModel):
    user_id: Union[int, float] = Field(...)
    token: str = Field(..., max_length=500)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuestions(BaseModel):
    category_slug: str = Field(..., max_length=50)
    difficulty: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    options: str = Field(..., max_length=100)
    correct_answer: str = Field(..., max_length=255)
    explanation: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    category_slug: str = Field(..., max_length=50)
    difficulty: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    options: str = Field(..., max_length=100)
    correct_answer: str = Field(..., max_length=255)
    explanation: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyChallengesId(BaseModel):
    id: str = Field(..., max_length=100)
    challenge_date_dt: str = Field(..., max_length=100)
    questions_snapshot: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAchievements(BaseModel):
    slug: str = Field(..., max_length=100)
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    criteria: Optional[str]=None
    xp_reward: Optional[Union[int, float]]=None
    coin_reward: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    criteria: Optional[str]=None
    xp_reward: Optional[Union[int, float]]=None
    coin_reward: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserAchievements(BaseModel):
    user_id: Union[int, float] = Field(...)
    achievement_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    achievement_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRefreshTokensId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    token: str = Field(..., max_length=500)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    category_slug: str = Field(..., max_length=50)
    is_daily_challenge: Optional[Union[int, float]]=None
    score: Optional[Union[int, float]]=None
    xp_earned: Optional[Union[int, float]]=None
    coins_earned: Optional[Union[int, float]]=None
    accuracy: Optional[Any]=None
    duration_seconds: Optional[Union[int, float]]=None
    answers_snapshot: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRefreshTokensIdQueryParams(BaseModel):
    """Query parameter validation for get_refresh_tokens_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyChallengesIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyChallengesIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRefreshTokensIdQueryParams(BaseModel):
    """Query parameter validation for delete_refresh_tokens_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
