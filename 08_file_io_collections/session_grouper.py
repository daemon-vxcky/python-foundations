from collections import defaultdict
from collections.abc import Iterable, Iterator
from datetime import datetime, timezone, timedelta
from typing import Any
import logging

def _parse_utc_timestamp(timestamp: Any) -> datetime | None:
    """Helper function to parse UTC timestamp to ISO 8601 Format.

    Args:
        timestamp (Any): Raw timestamp input

    Returns:
        datetime | None: If valid timestamp then returns a datetime object else return None
    """
    try:
        parsed_date=datetime.fromisoformat(timestamp)
        if parsed_date.tzinfo is None:
            return None
        return parsed_date.astimezone(timezone.utc)
    except (ValueError, TypeError):
        return None

def _drop_invalid_events(events: Iterable[tuple[Any, Any, Any]]) -> Iterator[tuple[str, datetime, str]]:
    """Helper function to drop invalid events.

    Args:
        events (Iterable[tuple[Any, Any, Any]]): List of events passed as input to the function.

    Yields:
        Iterator[tuple[str, datetime, str]]: return a Iterable object which contain valid events.
    """
    for record in events:
        if isinstance(record, tuple) and len(record)==3:
            user_id, timestamp, event = record
            if not isinstance(user_id, str) or not isinstance(event, str):
                continue
            user_id = user_id.strip()
            event = event.strip()
            if not user_id or not event:
                continue
            parsed_timestamp = _parse_utc_timestamp(timestamp=timestamp)
            if parsed_timestamp is None:
                continue
            yield (user_id, parsed_timestamp, event)

def group_user_sessions(events: Iterable[tuple[Any, Any, Any]], timeout_minutes: int = 30) -> dict[str, list[list[tuple[datetime, str]]]]:
    """Group the user sessions based on timestamps.

    Args:
        events (Iterable[tuple[Any, Any, Any]]): Collection of events passed as input to the function
        timeout_minutes (int, optional): The window between each sessions, defaults to 30.

    Returns:
        dict[str, list[list[tuple[datetime, str]]]]: Returns a collection of sessions grouped for each user.
    """
    if timeout_minutes<=0:
        logging.info(f'The timeout minutes value passed is invalid!')
        raise ValueError("timeout minutes must be positive")
    time_delta = timedelta(minutes=timeout_minutes)
    valid_events = _drop_invalid_events(events)
    bucket = defaultdict(list)
    seen = set()
    for record in valid_events:
        user_id, timestamp, event = record
        if record not in seen:
            bucket[user_id].append((timestamp, event))
            seen.add(record)
    result: dict[str, list[list[tuple[datetime, str]]]] = {}
    for user_id, user_events in bucket.items():
        user_events.sort(key=lambda item: item[0])
        sessions=[]
        current_session=[user_events[0]]
        prev_ts=user_events[0][0]
        for ts, action in user_events[1:]:
            delta=ts-prev_ts
            if delta>time_delta:
                sessions.append(current_session)
                current_session=[(ts, action)]
            else:
                current_session.append((ts, action))
            prev_ts=ts
        sessions.append(current_session)
        result[user_id]=sessions
    return result

raw_clickstream = [
    ("u_001", "2026-11-17T10:15:00Z", "view_home"),
    ("u_002", "2026-11-17T09:00:00Z", "login"),
    ("u_001", "2026-11-17T10:00:00Z", "login"),           # out of order
    ("u_001", "2026-11-17T10:30:00Z", "add_to_cart"),     # 15m gap -> same session
    ("u_001", "2026-11-17T11:00:00Z", "checkout_start"),  # exact 30m gap -> same session
    ("u_001", "2026-11-17T11:30:01Z", "purchase"),        # 30m 1s gap -> NEW session
    ("u_002", "2026-11-17T09:05:00Z", "search"),
    ("u_002", "2026-11-17T09:05:00Z", "search"),          # exact duplicate
    ("u_002", "2026-11-17T14:30:00+05:30", "view_item"),  # 09:00:00Z -> same session!
    ("u_002", "2026-11-17T10:10:00Z", "logout"),          # 70m gap -> NEW session
    ("u_003", "2026-11-17T12:00:00Z", "ping"),            # single-event user
    ("u_001", "INVALID_TS", "broken_event"),              # malformed timestamp
    (None, "2026-11-17T10:05:00Z", "ghost_action"),       # missing user_id
]

if __name__=="__main__":
    logging.basicConfig(level=logging.INFO)
    grouped_user_sessions = group_user_sessions(events=raw_clickstream, timeout_minutes=45)
    for user, sessions in grouped_user_sessions.items():
        print('userid: ', user, 'sessions: ',sessions)