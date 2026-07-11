from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import os
from datetime import datetime, timezone, timedelta

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def get_service():

    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file(
            "token.json",
            SCOPES,
        )

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "client_secret.json",
                SCOPES,
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    youtube = build(
        "youtube",
        "v3",
        credentials=creds,
    )

    return youtube


def get_channel():

    youtube = get_service()

    request = youtube.channels().list(
        part="snippet,statistics",
        mine=True,
    )

    response = request.execute()

    return response

def get_channel_info():

    data = get_channel()

    channel = data["items"][0]

    return {
        "title": channel["snippet"]["title"],
        "subscribers": channel["statistics"]["subscriberCount"],
        "videos": channel["statistics"]["videoCount"],
        "views": channel["statistics"]["viewCount"],
    }

from googleapiclient.discovery import build


from datetime import datetime, timedelta

def get_analytics():

    creds = get_service()._http.credentials

    analytics = build(
        "youtubeAnalytics",
        "v2",
        credentials=creds,
    )

    end_date = datetime.today()
    start_date = end_date - timedelta(days=28)

    start_date = start_date.strftime("%Y-%m-%d")
    end_date = end_date.strftime("%Y-%m-%d")

    response = analytics.reports().query(
        ids="channel==MINE",
        startDate=start_date,
        endDate=end_date,
        metrics="views,likes,comments,estimatedMinutesWatched,subscribersGained,subscribersLost",
    ).execute()

    return response

def get_analytics_summary():

    data = get_analytics()

    row = data["rows"][0]

    views = row[0]
    likes = row[1]
    comments = row[2]
    watch_minutes = row[3]
    subs_gained = row[4]
    subs_lost = row[5]

    like_rate = (likes / views * 100) if views else 0
    comment_rate = (comments / views * 100) if views else 0
    sub_rate = (subs_gained / views * 100) if views else 0

    return {
        "views": views,
        "likes": likes,
        "comments": comments,
        "watch_minutes": watch_minutes,
        "subs_gained": subs_gained,
        "subs_lost": subs_lost,
        "like_rate": round(like_rate, 2),
        "comment_rate": round(comment_rate, 2),
        "sub_rate": round(sub_rate, 2),
    }

def get_period_analytics(days):

    creds = get_service()._http.credentials

    analytics = build(
        "youtubeAnalytics",
        "v2",
        credentials=creds,
    )

    end_date = datetime.today()
    start_date = end_date - timedelta(days=days)

    response = analytics.reports().query(
        ids="channel==MINE",
        startDate=start_date.strftime("%Y-%m-%d"),
        endDate=end_date.strftime("%Y-%m-%d"),
        metrics="views,likes,comments,estimatedMinutesWatched,subscribersGained,subscribersLost",
    ).execute()

    return response

def get_all_analytics():

    data28 = get_period_analytics(28)
    data7 = get_period_analytics(7)

    row28 = data28["rows"][0] if data28.get("rows") else [0, 0, 0, 0, 0, 0]
    row7 = data7["rows"][0] if data7.get("rows") else [0, 0, 0, 0, 0, 0]

    return {

        "28": {
            "views": row28[0],
            "likes": row28[1],
            "comments": row28[2],
            "watch_minutes": row28[3],
            "subs_gained": row28[4],
            "subs_lost": row28[5],
        },

        "7": {
            "views": row7[0],
            "likes": row7[1],
            "comments": row7[2],
            "watch_minutes": row7[3],
            "subs_gained": row7[4],
            "subs_lost": row7[5],
        }

    }

def get_growth_analysis():

    stats = get_all_analytics()

    avg28 = stats["28"]["views"] / 28
    avg7 = stats["7"]["views"] / 7

    trend = "Artıyor" if avg7 > avg28 else "Düşüyor"

    like_rate = round(
        (stats["28"]["likes"] / stats["28"]["views"]) * 100, 2
    ) if stats["28"]["views"] else 0

    comment_rate = round(
        (stats["28"]["comments"] / stats["28"]["views"]) * 100, 2
    ) if stats["28"]["views"] else 0

    sub_rate = round(
        (
            (stats["28"]["subs_gained"] - stats["28"]["subs_lost"])
            / stats["28"]["views"]
        ) * 100,
        2,
    ) if stats["28"]["views"] else 0

    return {
        "stats": stats,
        "trend": trend,
        "avg28": round(avg28),
        "avg7": round(avg7),
        "like_rate": like_rate,
        "comment_rate": comment_rate,
        "sub_rate": sub_rate,
    }

def get_channel_check():

    service = get_service()

    channel = service.channels().list(
        part="snippet,brandingSettings,statistics",
        mine=True,
    ).execute()["items"][0]

    playlists = service.playlists().list(
        part="id",
        mine=True,
        maxResults=50,
    ).execute()

    snippet = channel["snippet"]
    branding = channel.get("brandingSettings", {}).get("channel", {})
    thumbnails = snippet.get("thumbnails", {})

    return {
        "description": bool(snippet.get("description")),
        "country": branding.get("country", "Belirtilmemiş"),
        "keywords": bool(branding.get("keywords")),
        "videos": int(channel["statistics"]["videoCount"]),
        "playlists": len(playlists.get("items", [])),
        "profile": bool(thumbnails),
    }

def get_last_video():

    service = get_service()

    response = service.search().list(
        part="snippet",
        forMine=True,
        type="video",
        order="date",
        maxResults=1,
    ).execute()

    item = response["items"][0]

    video_id = item["id"]["videoId"]

    video = service.videos().list(
        part="snippet,statistics",
        id=video_id,
    ).execute()["items"][0]

    return {
        "id": video_id,
        "title": video["snippet"]["title"],
        "description": video["snippet"]["description"],
        "thumbnail": video["snippet"]["thumbnails"]["high"]["url"],
        "published": video["snippet"]["publishedAt"],
        "views": int(video["statistics"].get("viewCount", 0)),
        "likes": int(video["statistics"].get("likeCount", 0)),
        "comments": int(video["statistics"].get("commentCount", 0)),
    }

from datetime import datetime, timezone


def get_last_video_analysis():

    video = get_last_video()

    views = video["views"]
    likes = video["likes"]
    comments = video["comments"]

    like_rate = round((likes / views) * 100, 2) if views else 0
    comment_rate = round((comments / views) * 100, 2) if views else 0

    published = datetime.fromisoformat(
        video["published"].replace("Z", "+00:00")
    )

    now = datetime.now(timezone.utc)

    delta = now - published

    if delta.days == 0:
        age = f"{delta.seconds // 3600} saat önce"
    else:
        age = f"{delta.days} gün önce"

    return {
        **video,
        "like_rate": like_rate,
        "comment_rate": comment_rate,
        "age": age,
    }