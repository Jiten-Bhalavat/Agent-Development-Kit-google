import json
import re
import uuid

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from .agent import recommendation_agent

APP_NAME = "Movie Recommender"
_session_service = InMemorySessionService()


async def get_recommendations(
    user_id: str,
    watched_movies: list[dict],
    available_movies: list[dict],
) -> list[dict]:
    """Run the ADK recommendation agent and return structured suggestions.

    The watched_movies list is passed as context so the agent personalizes
    results and never re-suggests an already-watched film.
    """
    watched_str = (
        "\n".join(
            f"- {m['title']} ({m['genre']}, {m['year']}, dir: {m['director']})"
            for m in watched_movies
        )
        if watched_movies
        else "None yet"
    )

    # Cap available list to avoid exceeding token limits
    available_str = "\n".join(
        f"- {m['title']} ({m['genre']}, {m['year']}, dir: {m['director']})"
        for m in available_movies[:30]
    )

    prompt = f"""Recommend 5 movies from the available list for this user.

WATCHED MOVIES:
{watched_str}

AVAILABLE MOVIES (not yet watched):
{available_str}

Return ONLY the JSON array of 5 recommendations."""

    session_id = str(uuid.uuid4())
    _session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=session_id,
    )

    runner = Runner(
        agent=recommendation_agent,
        app_name=APP_NAME,
        session_service=_session_service,
    )

    content = types.Content(role="user", parts=[types.Part(text=prompt)])

    final_response = ""
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=content,
    ):
        if (
            event.is_final_response()
            and event.content
            and event.content.parts
            and hasattr(event.content.parts[0], "text")
        ):
            final_response = event.content.parts[0].text.strip()

    json_match = re.search(r"\[.*\]", final_response, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

    return []
