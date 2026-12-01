import streamlit as st
from src.dashboard.api_client import api_post

st.set_page_config(page_title="Ingest — Ouralink PIP", page_icon="📥")
st.title("Ingest Feedback")

(
    tab_reddit,
    tab_hn,
    tab_rss,
    tab_csv,
    tab_transcript,
    tab_manual,
    tab_appstore,
    tab_playstore,
) = st.tabs(
    [
        "Reddit",
        "Hacker News",
        "RSS / Blogs",
        "CSV Upload",
        "Transcript Upload",
        "Manual Paste (Quora, etc.)",
        "Apple App Store",
        "Google Play",
    ]
)

with tab_reddit:
    st.caption("Live — pulls new posts from the configured subreddit(s) since the last sync.")
    subreddits = st.text_input("Subreddits (comma-separated)", value="Parenting")
    query = st.text_input("Keyword filter (optional)", key="reddit_query")
    if st.button("Sync Reddit"):
        with st.spinner("Fetching from Reddit and running the ingestion graph..."):
            resp = api_post(
                "/sync/reddit",
                json={
                    "subreddits": [s.strip() for s in subreddits.split(",") if s.strip()],
                    "query": query or None,
                },
            )
        if resp.status_code == 200:
            st.success(f"Ingested {resp.json()['items_ingested']} item(s).")
        else:
            st.error(f"Failed: {resp.status_code} {resp.text}")

with tab_hn:
    st.caption(
        "Live — Algolia's public Hacker News Search API, no credentials required. "
        "Searches stories and comments by keyword."
    )
    hn_query = st.text_input("Search query", value="parenting", key="hn_query")
    hn_source_name = st.text_input("Source name", value="hacker_news_sync", key="hn_source")
    if st.button("Sync Hacker News"):
        with st.spinner("Searching Hacker News and running the ingestion graph..."):
            resp = api_post(
                "/sync/hacker-news",
                json={"source_name": hn_source_name, "query": hn_query, "limit": 100},
            )
        if resp.status_code == 200:
            st.success(f"Ingested {resp.json()['items_ingested']} item(s).")
        else:
            st.error(f"Failed: {resp.status_code} {resp.text}")

with tab_rss:
    st.caption("Live — any public RSS/Atom feed (blogs, Medium publications, forums).")
    feed_url = st.text_input("Feed URL", placeholder="https://example.com/feed")
    rss_source_name = st.text_input("Source name", key="rss_source")
    if st.button("Sync RSS feed", disabled=not (feed_url and rss_source_name)):
        with st.spinner("Fetching the feed and running the ingestion graph..."):
            resp = api_post(
                "/sync/rss", json={"source_name": rss_source_name, "feed_url": feed_url}
            )
        if resp.status_code == 200:
            st.success(f"Ingested {resp.json()['items_ingested']} item(s).")
        else:
            st.error(f"Failed: {resp.status_code} {resp.text}")

with tab_csv:
    st.caption("Any CSV/Excel export — support tickets, survey dumps, review exports.")
    csv_file = st.file_uploader("File", type=["csv", "xlsx", "xls"], key="csv_file")
    text_column = st.text_input("Text column name", key="csv_text_col")
    source_name = st.text_input("Source name", value="csv_upload", key="csv_source")
    if st.button("Ingest CSV", disabled=not (csv_file and text_column)) and csv_file is not None:
        with st.spinner("Running the ingestion graph over each row..."):
            resp = api_post(
                "/ingest/csv",
                files={"file": (csv_file.name, csv_file.getvalue())},
                data={"text_column": text_column, "source_name": source_name},
            )
        if resp.status_code == 200:
            st.success(f"Ingested {resp.json()['items_ingested']} item(s).")
        else:
            st.error(f"Failed: {resp.status_code} {resp.text}")

with tab_transcript:
    st.caption("Interview transcripts / research notes — .txt, .md, .docx, .pdf.")
    t_file = st.file_uploader("File", type=["txt", "md", "docx", "pdf"], key="t_file")
    participant = st.text_input("Participant (optional)", key="t_participant")
    if st.button("Ingest transcript", disabled=not t_file) and t_file is not None:
        with st.spinner("Chunking and running the ingestion graph..."):
            resp = api_post(
                "/ingest/transcript",
                files={"file": (t_file.name, t_file.getvalue())},
                data={"participant": participant},
            )
        if resp.status_code == 200:
            st.success(f"Ingested {resp.json()['items_ingested']} chunk(s).")
        else:
            st.error(f"Failed: {resp.status_code} {resp.text}")

with tab_manual:
    st.caption(
        "For sources with no compliant API (Quora has none; scraping breaches ToS). "
        "Paste text you've manually copied — nothing is scraped."
    )
    platform = st.selectbox("Platform", ["quora", "facebook_group", "other"])
    pasted_text = st.text_area("Paste the post/answer text")
    source_url = st.text_input("Source URL (optional)")
    if st.button("Ingest pasted text", disabled=not pasted_text):
        with st.spinner("Running the ingestion graph..."):
            resp = api_post(
                "/ingest/manual",
                json={
                    "entries": [{"text": pasted_text, "url": source_url or None}],
                    "platform": platform,
                },
            )
        if resp.status_code == 200:
            st.success(f"Ingested {resp.json()['items_ingested']} item(s).")
        else:
            st.error(f"Failed: {resp.status_code} {resp.text}")

with tab_appstore:
    st.caption(
        "Live, official App Store Connect API — requires a real App Store Connect API key "
        "(Users and Access > Integrations, in App Store Connect) and a published app."
    )
    as_app_id = st.text_input("Apple App ID")
    as_key_id = st.text_input("Key ID")
    as_issuer_id = st.text_input("Issuer ID")
    as_key_path = st.text_input("Private key path (.p8 file, on the server running the API)")
    if st.button(
        "Sync App Store reviews",
        disabled=not (as_app_id and as_key_id and as_issuer_id and as_key_path),
    ):
        with st.spinner("Fetching reviews and running the ingestion graph..."):
            resp = api_post(
                "/sync/app-store-reviews",
                json={
                    "app_id": as_app_id,
                    "key_id": as_key_id,
                    "issuer_id": as_issuer_id,
                    "private_key_path": as_key_path,
                },
            )
        if resp.status_code == 200:
            st.success(f"Ingested {resp.json()['items_ingested']} item(s).")
        else:
            st.error(f"Failed: {resp.status_code} {resp.text}")

with tab_playstore:
    st.caption(
        "Live, official Android Publisher API — requires a real Google Play Console service "
        "account with access to the app listing, and a published app."
    )
    gp_package = st.text_input("Package name", placeholder="com.ouralink.app")
    gp_sa_path = st.text_input("Service account JSON path (on the server running the API)")
    if st.button("Sync Google Play reviews", disabled=not (gp_package and gp_sa_path)):
        with st.spinner("Fetching reviews and running the ingestion graph..."):
            resp = api_post(
                "/sync/google-play-reviews",
                json={"package_name": gp_package, "service_account_json_path": gp_sa_path},
            )
        if resp.status_code == 200:
            st.success(f"Ingested {resp.json()['items_ingested']} item(s).")
        else:
            st.error(f"Failed: {resp.status_code} {resp.text}")
